from django.contrib import admin
from .models import User, Category, QuizQuestion, Answer, GameSession, PlayerScore, PlayerAnswer

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    # Liste des colonnes visibles dans l'admin
    list_display = ('username', 'email', 'total_score', 'Role', 'is_staff', 'is_admin')
    
    # Organisation des champs dans le formulaire d'édition
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Progression', {'fields': ('total_score', 'Role')}),
        ('Permissions', {'fields': ('is_staff', 'is_admin', 'is_superuser', 'is_active')}),
    )

admin.site.register(Category)
admin.site.register(QuizQuestion)
admin.site.register(Answer)
admin.site.register(GameSession)
admin.site.register(PlayerScore)
admin.site.register(PlayerAnswer)