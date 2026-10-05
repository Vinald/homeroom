from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import AssistantPermission
from .serializers import AssistantQuerySerializer
from .service import handle_message


class AssistantAskView(APIView):
    """
    POST {"question": "..."} — rule-based assistant, answers read-only
    questions about attendance/fees.
    """

    permission_classes = [AssistantPermission]

    def post(self, request):
        serializer = AssistantQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        answer = handle_message(data["question"])
        return Response({"answer": answer})
