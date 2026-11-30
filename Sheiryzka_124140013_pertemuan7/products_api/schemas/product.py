from marshmallow import Schema, fields, validate

from .category import CategorySchema


class ProductSchema(Schema):
    id = fields.Integer(dump_only=True)
    category_id = fields.Integer(required=True)
    category = fields.Nested(CategorySchema, dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    description = fields.String(allow_none=True, validate=validate.Length(max=500))
    harga_idr = fields.Integer(required=True, strict=True, validate=validate.Range(min=1))
    sku = fields.String(required=True, validate=validate.Length(min=5, max=50))
    is_active = fields.Boolean(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ProductCreateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    description = fields.String(
        allow_none=True, load_default=None, validate=validate.Length(max=500)
    )
    harga_idr = fields.Integer(required=True, strict=True, validate=validate.Range(min=1))
    sku = fields.String(required=True, validate=validate.Length(min=5, max=50))
    category_id = fields.Integer(required=True, strict=True)


class ProductUpdateSchema(Schema):
    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(allow_none=True, validate=validate.Length(max=500))
    harga_idr = fields.Integer(strict=True, validate=validate.Range(min=1))
    category_id = fields.Integer(strict=True)
