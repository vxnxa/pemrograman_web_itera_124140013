def includeme(config):
    config.add_route("home", "/")
    config.add_route("cors", "/{path:.*}", request_method="OPTIONS")

    config.add_route("categories_list", "/api/v1/categories", request_method="GET")
    config.add_route("categories_create", "/api/v1/categories", request_method="POST")
    config.add_route(
        "category_detail", r"/api/v1/categories/{id:\d+}", request_method="GET"
    )
    config.add_route(
        "category_update", r"/api/v1/categories/{id:\d+}", request_method="PUT"
    )
    config.add_route(
        "category_delete", r"/api/v1/categories/{id:\d+}", request_method="DELETE"
    )

    config.add_route("products_list", "/api/v1/products", request_method="GET")
    config.add_route("products_create", "/api/v1/products", request_method="POST")
    config.add_route(
        "product_detail", r"/api/v1/products/{id:\d+}", request_method="GET"
    )
    config.add_route(
        "product_update", r"/api/v1/products/{id:\d+}", request_method="PUT"
    )
    config.add_route(
        "product_delete", r"/api/v1/products/{id:\d+}", request_method="DELETE"
    )
