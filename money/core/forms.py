from django.forms import ModelForm, TextInput
from django.forms.fields import TypedChoiceField


class BaseModelForm(ModelForm):
    def get_model_name(self):
        return self.Meta.model._meta.verbose_name


class BaseViewForm(BaseModelForm):
    def __init__(self, *args, **kwargs):
        super(self.form_class, self).__init__(*args, **kwargs)
        for field in self.fields:
            if type(self.fields[field]) is TypedChoiceField:
                self.fields[field].widget = TextInput()

            self.fields[field].required = False
            self.fields[field].widget.attrs['readonly'] = True
