from .roles import is_staff_user, is_studio_member


def roles(request):
    return {
        "is_studio_member": is_studio_member(request.user),
        "is_staff_user": is_staff_user(request.user),
    }