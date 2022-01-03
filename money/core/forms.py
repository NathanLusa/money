from django.forms import ModelForm


class BaseModelForm(ModelForm):
    def get_model_name(self):
        return self.Meta.model._meta.verbose_name
