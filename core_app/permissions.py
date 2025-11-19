#++++++++++++++++++++ Custom Permissions for HMS +++++++++++++++++++++++++++
#+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++


from rest_framework import permissions

class IsOrganizationMember(permissions.BasePermission):
    """Permission to only allow staff members of an organization to access its data..."""
    def has_permission(self, request, view):
        # Allow read access to all authenticated users for now
        # U can customize this based on your requirements
        return request.user and request.user.is_authenticated


    def has_object_permission(self, request, view, obj):
        # Check if the users' organization matches the object's organization
        if hasattr(request.user, 'staff_profile'):
            user_org = request.user.staff_profile.organization
            
            #Handle different object types
            if hasattr(obj, 'organization'):
                return obj.organization == user_org
            elif hasattr(obj, 'patient'):
                return obj.patient.organization == user_org
            elif hasattr(obj, 'staff'):
                return obj.staff.organization == user_org
            elif hasattr(obj, 'ward'):
                return obj.ward.organization == user_org
        return False



class IsClinicalStaff(permissions.BasePermission):
    """Permission to only allow clinical staff to perform certain actions.
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        if hasattr(request.user, 'staff_profile'):
            return request.user.staff_profile.is_clinical
        
        return False



class IsDoctor(permissions.BasePermission):
    """Permission to only allow doctors to perform certain actions...........
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        if hasattr(request.user, 'staff_profile'):
            return hasattr(request.user.staff_profile, 'doctor_profile')
        
        return False



class CanAccessPatientData(permissions.BasePermission):
    """Permission to control access to patient data.
    Clinical staff can access all, non-clinical only with specific roles.
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # admin users have full access
        if request.user.is_staff:
            return True
        
        #clinical staff have read/write access
        if hasattr(request.user, 'staff_profile') and request.user.staff_profile.is_clinical:
            return True
        
        #non-clinical staff might have limited access
        if hasattr(request.user, 'staff_profile'):
            # Check specific roles for non-clinical staff
            allowed_roles = ['billing', 'reception', 'admin']
            return request.user.staff_profile.roles.filter(name__in=allowed_roles).exists()
        
        return False


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Object-level permission to only allow owners of an object to edit it.
      Assumes the model instance has a `user` attribute....
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        #so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        #instance must have an attribute named `user`.
        return obj.user == request.user