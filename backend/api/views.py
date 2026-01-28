from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
import pandas as pd

from .serializers import CSVUploadSerializer
from .models import Dataset


class UploadCSVView(GenericAPIView):
    serializer_class = CSVUploadSerializer
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        file = serializer.validated_data["file"]

        # ---------- CSV PROCESSING ----------
        df = pd.read_csv(file)

        # Normalize headers
        df.columns = [c.strip() for c in df.columns]

        columns = list(df.columns)

        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        categorical_cols = df.select_dtypes(exclude="number").columns.tolist()

        numeric_summary = {}
        for col in numeric_cols:
            numeric_summary[col] = {
                "mean": float(df[col].mean()),
                "min": float(df[col].min()),
                "max": float(df[col].max()),
            }

        categorical_summary = {}
        for col in categorical_cols:
            categorical_summary[col] = df[col].value_counts().to_dict()

        # ---------- SAVE TO DATABASE ----------
        Dataset.objects.create(
            columns=columns,
            rows=df.to_dict(orient="records"),
            numeric_summary=numeric_summary,
            categorical_summary=categorical_summary,
        )

        # ---------- RESPONSE ----------
        return Response(
            {
                "columns": columns,
                "numeric_summary": numeric_summary,
                "categorical_summary": categorical_summary,
            },
            status=status.HTTP_201_CREATED,
        )


class DatasetHistoryView(ListAPIView):
    queryset = Dataset.objects.order_by("-uploaded_at")[:5]

    def list(self, request, *args, **kwargs):
        data = []
        for d in self.get_queryset():
            data.append(
                {
                    "uploaded_at": d.uploaded_at,
                    "columns": d.columns,
                    "numeric_summary": d.numeric_summary,
                    "categorical_summary": d.categorical_summary,
                }
            )
        return Response(data)
