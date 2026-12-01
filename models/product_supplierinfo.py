# -*- coding: utf-8 -*-
from odoo import _, fields, models


class ProductSupplierinfo(models.Model):
    """Descuentos escalonados en la lista de precios del proveedor.

    Réplica de lo que en O17 estaba hecho con Studio (los seis campos
    `x_studio_*`) más la acción de servidor «Lupitini : Actualiza precio de
    compra». Acá los campos son propios y la acción es un botón del modelo.

    El precio de compra se arma aplicando los cinco descuentos EN CASCADA sobre
    el valor inicial —no sumándolos—: un 10% y un 5% dan 14,5% de descuento
    total, no 15%. Medido contra O17 el 18/08/2026: la fórmula reproduce el
    `price` de las 5.850 líneas que tienen valor inicial, exacto y sin una sola
    excepción.
    """

    _inherit = 'product.supplierinfo'

    yaguven_valor_inicial = fields.Monetary(
        string='Valor Inicial', currency_field='currency_id',
        help='Precio de lista del proveedor, antes de los descuentos.')
    yaguven_dto_1 = fields.Float(string='1° Dto', digits=(16, 2))
    yaguven_dto_2 = fields.Float(string='2° Dto', digits=(16, 2))
    yaguven_dto_3 = fields.Float(string='3° Dto', digits=(16, 2))
    yaguven_dto_4 = fields.Float(string='4° Dto', digits=(16, 2))
    yaguven_dto_5 = fields.Float(string='5° Dto', digits=(16, 2))

    def _yaguven_precio_con_dtos(self):
        """Valor inicial menos los cinco descuentos, en cascada."""
        self.ensure_one()
        precio = self.yaguven_valor_inicial or 0.0
        for dto in (self.yaguven_dto_1, self.yaguven_dto_2, self.yaguven_dto_3,
                    self.yaguven_dto_4, self.yaguven_dto_5):
            precio *= (1.0 - (dto or 0.0) / 100.0)
        return precio

    def action_yaguven_actualizar_precio_compra(self):
        """Escribe el precio de la línea y el costo del producto.

        Cuatro diferencias con la acción de servidor de O17, todas deliberadas:

        1. SIN `env.cr.commit()`. El original commiteaba dentro del bucle: si algo
           fallaba a mitad de camino quedaban unas líneas actualizadas y otras no,
           sin forma de volver atrás. Acá o se aplica todo o no se aplica nada.
        2. `standard_price` se escribe CON la compañía explícita. Es un campo
           `company_dependent`: escribirlo sin contexto lo guarda en la compañía
           activa del usuario, que puede no ser la de la línea.
        3. Una línea SIN valor inicial no se toca. El original le habría puesto
           costo 0,00 al producto en silencio — y hay 1.036 líneas así.
        4. Se opera sobre el recordset; el original hacía un `browse` del id que
           ya tenía.
        """
        tocadas = salteadas = 0
        for linea in self:
            if not linea.yaguven_valor_inicial:
                salteadas += 1
                continue
            precio = linea._yaguven_precio_con_dtos()
            compania = linea.company_id or self.env.company
            # Primero la línea, con los permisos del usuario: si no puede tocar la lista de
            # precios del proveedor, se frena acá y no se escribe nada.
            linea.write({'price': precio})
            if linea.product_tmpl_id:
                # El costo con sudo: quien actualiza precios de compra no necesita el permiso
                # «Productos / Crear», que habilita editar cualquier dato del producto
                # (pedido de Anael 01/12/2026 para Julián). Sólo se escribe el costo.
                linea.product_tmpl_id.sudo().with_company(compania).write(
                    {'standard_price': precio})
            tocadas += 1

        if salteadas:
            mensaje = _(
                '%(tocadas)s actualizadas. %(salteadas)s sin valor inicial: '
                'no se tocaron, para no dejar el costo en cero.',
                tocadas=tocadas, salteadas=salteadas)
        else:
            mensaje = _('%(tocadas)s actualizadas.', tocadas=tocadas)
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {'message': mensaje, 'type': 'info', 'sticky': False},
        }
