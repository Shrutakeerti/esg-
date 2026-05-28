from rest_framework import serializers

from apps.normalization.models import NormalizedActivity


class NormalizedActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = NormalizedActivity
        fields = "__all__"
        read_only_fields = ("tenant", "locked", "approved_by", "approved_at")
