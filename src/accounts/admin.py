from django.contrib import admin

from accounts.models import AccountBalance, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "is_active", "created_at")
    search_fields = ("email",)
    ordering = ("-created_at",)


@admin.register(AccountBalance)
class AccountBalanceAdmin(admin.ModelAdmin):
    list_display = ("user", "available_amount", "locked_amount", "currency")
    search_fields = ("user__email",)
