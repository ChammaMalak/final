from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire.")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('Role', 'Admin')
        return self.create_user(username, email, password=password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(max_length=100, unique=True)
    passwordHash = models.CharField(max_length=255) 
    Role = models.CharField(max_length=20, default='Player') # 'Player', 'Admin'
    total_score = models.IntegerField(default=0)
    ControlTimestamp = models.DateTimeField(null=True, blank=True)
    @property
    def current_level(self):
        return (self.total_score // 100) + 1

    @property
    def progress_to_next(self):
        return self.total_score % 100


# Champs techniques requis par Django pour l'authentification
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    # C'est ici que l'erreur se règle :
    USERNAME_FIELD = 'username'  # Le champ pour se connecter
    REQUIRED_FIELDS = ['email']   # Champs demandés lors du createsuperuser
    def __str__(self):
        return self.username

    class Meta:
        db_table = 'user' 


class Category(models.Model):
    descriptor = models.CharField(max_length=100)

    def __str__(self):
        return self.descriptor
    
    class Meta:
        db_table = 'category'

class QuizQuestion(models.Model):
    text = models.TextField()
    
    Category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='questions')
    Difficulty = models.IntegerField()  
    TimeLimit = models.IntegerField()   

    def __str__(self):
        return self.text[:50]
    
    class Meta:
        db_table = 'quiz_question'


# NOTE: Fusionne CorrectAnswer et IncorrectAnswer
class Answer(models.Model):
    text = models.CharField(max_length=255)
    Question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='answers')
    
    IsCorrect = models.BooleanField(default=False) 
    
    # Contrainte pour s'assurer qu'il n'y a qu'une seule bonne réponse
    class Meta:
        constraints = [
           models.UniqueConstraint(fields=['Question', 'IsCorrect'], condition=models.Q(IsCorrect=True), name='unique_correct_answer')
       ]

    def __str__(self):
        return f"{self.Question.id}: {self.text[:30]}"
    
    class Meta:
        db_table = 'answer'

class GameSession(models.Model):
    PinCode = models.CharField(max_length=10, unique=True)
    
    Category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='sessions')
    
    Difficulty = models.IntegerField()
    Time = models.DateTimeField(auto_now_add=True) 
    def __str__(self):
        return f"Session: {self.PinCode}"
    
    class Meta:
        db_table = 'game_session'


class PlayerScore(models.Model):
 
    Session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name='scores')
    User = models.ForeignKey(User, on_delete=models.CASCADE, related_name='scores')
    
    Score = models.IntegerField(default=0)
    Time = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = (('Session', 'User'),)
        db_table = 'player_score'

class PlayerAnswer(models.Model):
    
    Question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='player_responses')
    User = models.ForeignKey(User, on_delete=models.CASCADE, related_name='answers')
    Session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name='player_responses')
    
    Answer = models.ForeignKey(Answer, on_delete=models.SET_NULL, null=True, blank=True, related_name='player_selections')
    
    SubmitTimestamp = models.DateTimeField(auto_now_add=True)
    IsCorrect = models.BooleanField()
    ReactionTime = models.IntegerField(null=True, blank=True) 
    
    class Meta:
       
        unique_together = (('Question', 'User', 'Session'),)
        db_table = 'player_answer'
