from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.product import (
    ProductCreateSchema,
    ProductSchema,
    ProductUpdateSchema,
)
from ..services.product import ProductService


def _read_payload(request):
    try:
        payload = request.json_body
    except (ValueError, UnicodeDecodeError):
        raise HTTPBadRequest(json_body={"errors": {"body": ["Invalid JSON payload"]}})
    if not isinstance(payload, dict):
        raise HTTPBadRequest(json_body={"errors": {"body": ["Expected a JSON object"]}})
    return payload


def _load(schema, payload):
    try:
        return schema.load(payload)
    except ValidationError as error:
        raise HTTPBadRequest(json_body={"errors": error.messages})


def _get_active_product(request):
    product = ProductService.get_product_by_id(
        request.dbsession, int(request.matchdict["id"])
    )
    if product is None or not product.is_active:
        raise HTTPNotFound(json_body={"error": "Product not found"})
    return product


@view_config(route_name="products_list", request_method="GET", renderer="json")
def get_products(request):
    products = ProductService.get_all_products(request.dbsession)
    return {"products": ProductSchema(many=True).dump(products)}


@view_config(route_name="products_create", request_method="POST", renderer="json")
def create_product(request):
    payload = _read_payload(request)
    data = _load(ProductCreateSchema(), payload)
    if ProductService.get_product_by_sku(request.dbsession, data["sku"]):
        raise HTTPBadRequest(json_body={"errors": {"sku": ["SKU already exists"]}})

    try:
        product = ProductService.create_product(request.dbsession, data)
    except ValueError as error:
        raise HTTPBadRequest(json_body={"errors": {"category_id": [str(error)]}})

    request.response.status = 201
    return ProductSchema().dump(product)


@view_config(route_name="product_detail", request_method="GET", renderer="json")
def get_product(request):
    product = _get_active_product(request)
    return ProductSchema().dump(product)


@view_config(route_name="product_update", request_method="PUT", renderer="json")
def update_product(request):
    product = _get_active_product(request)
    payload = _read_payload(request)
    data = _load(ProductUpdateSchema(), payload)
    if not data:
        raise HTTPBadRequest(json_body={"errors": {"body": ["No fields to update"]}})

    try:
        updated = ProductService.update_product(request.dbsession, product, data)
    except ValueError as error:
        raise HTTPBadRequest(json_body={"errors": {"category_id": [str(error)]}})
    return ProductSchema().dump(updated)


@view_config(route_name="product_delete", request_method="DELETE")
def delete_product(request):
    product = _get_active_product(request)
    ProductService.delete_product(request.dbsession, product)
    return HTTPNoContent()
