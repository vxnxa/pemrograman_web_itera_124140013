from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.category import (
    CategoryCreateSchema,
    CategorySchema,
    CategoryUpdateSchema,
)
from ..services.category import CategoryService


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


def _get_active_category(request):
    category = CategoryService.get_category_by_id(
        request.dbsession, int(request.matchdict["id"])
    )
    if category is None or not category.is_active:
        raise HTTPNotFound(json_body={"error": "Category not found"})
    return category


@view_config(route_name="categories_list", request_method="GET", renderer="json")
def get_categories(request):
    categories = CategoryService.get_all_categories(request.dbsession)
    return {"categories": CategorySchema(many=True).dump(categories)}


@view_config(route_name="categories_create", request_method="POST", renderer="json")
def create_category(request):
    payload = _read_payload(request)
    data = _load(CategoryCreateSchema(), payload)
    if CategoryService.get_category_by_name(request.dbsession, data["name"]):
        raise HTTPBadRequest(json_body={"errors": {"name": ["Name already exists"]}})

    category = CategoryService.create_category(request.dbsession, data)
    request.response.status = 201
    return CategorySchema().dump(category)


@view_config(route_name="category_detail", request_method="GET", renderer="json")
def get_category(request):
    category = _get_active_category(request)
    return CategorySchema().dump(category)


@view_config(route_name="category_update", request_method="PUT", renderer="json")
def update_category(request):
    category = _get_active_category(request)
    payload = _read_payload(request)
    data = _load(CategoryUpdateSchema(), payload)
    if not data:
        raise HTTPBadRequest(json_body={"errors": {"body": ["No fields to update"]}})

    if "name" in data:
        duplicate = CategoryService.get_category_by_name(request.dbsession, data["name"])
        if duplicate is not None and duplicate.id != category.id:
            raise HTTPBadRequest(json_body={"errors": {"name": ["Name already exists"]}})

    updated = CategoryService.update_category(request.dbsession, category, data)
    return CategorySchema().dump(updated)


@view_config(route_name="category_delete", request_method="DELETE")
def delete_category(request):
    category = _get_active_category(request)
    try:
        CategoryService.delete_category(request.dbsession, category)
    except ValueError as error:
        raise HTTPBadRequest(json_body={"errors": {"category": [str(error)]}})
    return HTTPNoContent()
