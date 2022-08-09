from django.db import models
from django.db.models import Value


class BaseModel(models.Model):
    create_time = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        # ordering = ['-created_at', '-updated_at']


class NameModelMixin(models.Model):
    name = models.CharField(max_length=255, blank=False, null=False)

    class Meta:
        abstract = True

    def __str__(self):
        return self.name


class CrudNameModelMixin(BaseModel, NameModelMixin):
    class Meta:
        abstract = True


class BaseManager(models.Manager):
    pass


class BaseQuerySet(models.QuerySet):
    def add_dummy_group(self):
        return self.annotate(dummy_group_by=Value(1)).values('dummy_group_by')
