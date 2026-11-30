from pyramid.view import view_config


@view_config(route_name="home", request_method="GET", renderer="json")
def home(request):
    return {
        "service": "ProductsAPI",
        "endpoints": ["/api/v1/categories", "/api/v1/products"],
    }
