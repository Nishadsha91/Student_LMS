import django_filters
from .models import Course

class CourseFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(
        method='filter_by_title_desc',
        label="Search Courses"
    )
    tags = django_filters.CharFilter(
        method='filter_by_tags',
        label="Search by Tags"
    )

    class Meta:
        model = Course
        fields = ['category']  

    def filter_by_title_desc(self, queryset, name, value):
        return queryset.filter(
            title__icontains=value
        ) | queryset.filter(
            description__icontains=value
        )

    def filter_by_tags(self, queryset, name, value):
        return queryset.filter(tags__icontains=value)
