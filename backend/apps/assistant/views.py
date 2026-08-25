from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import AssistantPermission
from .serializers import AssistantQuerySerializer
from .service import handle_message


class AssistantAskView(APIView):
    """
    POST {"question": "...", "pending_action": <echoed from a prior response, or omitted>}
    Rule-based assistant: answers read-only questions about a school's attendance/fees,
    or (platform admin only) walks through creating a new school.
    """

    permission_classes = [AssistantPermission]

    def post(self, request):
        serializer = AssistantQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        school_id = data.get("school") if user.role == user.Role.PLATFORM_ADMIN else user.school_id

        answer, pending_action = handle_message(
            data["question"], school_id, user, data.get("pending_action")
        )
        return Response({"answer": answer, "pending_action": pending_action})
