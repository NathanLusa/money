from django.urls import path


def get_urlpatterns(class_view_list):
    urls = []
    for class_view in class_view_list:
        view = class_view()
        if view.list_class_view:
            urls.append(path(view.model._meta.model_name,
                             view.list_class_view.as_view(), name=view.list_url_name))

        if view.create_class_view:
            urls.append(path(view.model._meta.model_name + '/create',
                             view.create_class_view.as_view(), name=view.create_url_name))

        if view.view_class_view:
            urls.append(path(view.model._meta.model_name + '/<int:pk>',
                             view.view_class_view.as_view(), name=view.view_url_name))

        if view.update_class_view:
            urls.append(path(view.model._meta.model_name + '/edit/<int:pk>',
                             view.update_class_view.as_view(), name=view.update_url_name))

        if view.delete_class_view:
            urls.append(path(view.model._meta.model_name + '/delete/<int:pk>',
                             view.delete_class_view.as_view(), name=view.delete_url_name))

    return urls
