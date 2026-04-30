from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import Http404
from memorization.models import Memorization
from classes.models import Feedback
from quran.models import Ayah
from .models import User, ParentProfile  # make sure ParentProfile is imported


class ParentDashboardView(APIView):
    def get(self, request, parent_id):
        # Get parent user
        try:
            parent = User.objects.get(id=parent_id)
        except User.DoesNotExist:
            raise Http404("Parent not found.")

        # Ensure ParentProfile exists
        if not hasattr(parent, 'parentprofile'):
            ParentProfile.objects.create(user=parent)

        # Get children safely
        children = parent.parentprofile.children.all()

        data = []
        total_ayahs = Ayah.objects.count()

        for child in children:
            memorized = Memorization.objects.filter(
                student=child,
                memorized=True
            ).count()

            feedbacks = Feedback.objects.filter(student=child).values('message', 'date_sent')

            percentage = (memorized / total_ayahs) * 100 if total_ayahs > 0 else 0

            data.append({
                "child_name": child.username,
                "memorized": memorized,
                "completion_percentage": round(percentage, 2),
                "feedbacks": list(feedbacks)
            })

        # Return empty list if no children, otherwise return their data
        return Response(data)


