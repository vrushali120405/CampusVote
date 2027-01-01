def portal(request):
    user = request.user
    return {'portal_admin': user.is_authenticated and (user.is_superuser or user.role == 'admin')}
