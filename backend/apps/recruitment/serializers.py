from rest_framework import serializers
from apps.recruitment.models import Candidate, Interview, JobOpening


class JobOpeningSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    designation_title = serializers.CharField(source='designation.title', read_only=True)
    candidate_count = serializers.SerializerMethodField()

    class Meta:
        model = JobOpening
        fields = [
            'id', 'title', 'department', 'department_name', 'designation', 'designation_title',
            'employment_type', 'positions_count', 'location', 'experience_required',
            'salary_range', 'description', 'status', 'closing_date', 'candidate_count', 'created_at',
        ]

    def get_candidate_count(self, obj):
        return obj.candidates.filter(is_deleted=False).count()


class InterviewSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source='candidate.full_name', read_only=True)
    interviewer_name = serializers.CharField(source='interviewer.full_name', read_only=True)

    class Meta:
        model = Interview
        fields = '__all__'


class CandidateSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job_opening.title', read_only=True)
    department_name = serializers.CharField(source='job_opening.department.name', read_only=True)
    interviews = InterviewSerializer(many=True, read_only=True)

    class Meta:
        model = Candidate
        fields = [
            'id', 'job_opening', 'job_title', 'department_name', 'full_name', 'email',
            'phone', 'resume', 'source', 'stage', 'notes', 'converted_employee',
            'interviews', 'created_at',
        ]
        read_only_fields = ['converted_employee']

