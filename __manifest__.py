# -*- coding: utf-8 -*-
{
    'name': 'Yagüven — Descuentos en lista de precios de proveedor',
    'summary': 'Valor inicial y cinco descuentos en cascada, con actualización '
               'del precio de compra y del costo del producto',
    'description': """
Réplica en Odoo 19 de lo que en la versión 17 estaba resuelto con Studio: los seis
campos de la lista de precios del proveedor (valor inicial y cinco descuentos) más
la acción «Lupitini : Actualiza precio de compra».

El precio de compra sale de aplicar los cinco descuentos EN CASCADA sobre el valor
inicial. El botón escribe ese precio en la línea y, además, el costo
(`standard_price`) de la plantilla del producto.
""",
    'version': '19.0.1.0.0',
    'author': 'Guvens Consultora',
    'website': 'https://yaguven.com',
    'category': 'Purchases',
    # `product.supplierinfo` es del módulo `product`; las vistas de lista y
    # formulario que se heredan acá las define `purchase`.
    'depends': ['purchase'],
    'data': [
        'views/product_supplierinfo_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
