from rest_framework import serializers
from .models import Role, Staff, Doctor, Shift, StaffSchedule
from django.contrib.auth import get_user_model

User = get_user_model()


# Staff & HR serializers --------------------------------------------
class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = '__all__'


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'is_active')


class StaffSerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source = 'user', read_only = True)
    organization_name = serializers.CharField(source = 'organization.name', read_only = True)
    department_name = serializers.CharField(source = 'department.name', read_only = True, allow_null = True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Staff
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_full_name(self, obj):
        return f"{obj.user.get_full_name()}"
    

class StaffDetailSerializer(serializers.ModelSerializer):
    """Extended staff serializer with schedules and roles"""

    schedules = serializers.SerializerMethodField()
    role_names = serializers.SerializerMethodField()

    def get_schedules(self, obj):
        schedules = obj.schedules.all()[:7]  # Next 7 days
        return StaffScheduleSerializer(schedules, many=True).data

    def get_role_names(self, obj):
        return [role.name for role in obj.roles.all()]
    

class DoctorSerializer(serializers.ModelSerializer):
    staff_details = StaffSerializer(source = 'staff', read_only = True)
    full_name = serializers.ReadOnlyField()
    department_name = serializers.CharField(source = 'department.name', read_only = True, allow_null = True)

    class Meta:
        model = Doctor
        fields = '_all__'
        read_only_fields = ('id', 'full_name')


class ShiftSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source='organization.name', read_only=True)

    class Meta:
        model = Shift
        fields = '__all__'


class StaffScheduleSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source = 'staff.user.get_full_name', read_only = True)
    shift_name = serializers.CharField(source = 'shift.name', read_only = True)
    shift_times = serializers.SerializerMethodField()

    class Meta:
        model = StaffSchedule
        fields = '__all__'

    def get_shift_times(self, obj):
        return {
            'start_time': obj.shift.start_time,
            'end_time' : obj.shift.end_time
        }

