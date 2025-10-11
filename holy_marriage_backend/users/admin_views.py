from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.db.models import Q

User = get_user_model()


@staff_member_required
def pending_approvals(request):
    """
    View to show users pending admin approval
    """
    pending_users = User.objects.filter(
        is_admin_approved=False,
        is_active=True
    ).order_by('-date_joined')
    
    context = {
        'pending_users': pending_users,
        'title': 'Pending User Approvals'
    }
    
    return render(request, 'admin/users/pending_approvals.html', context)
