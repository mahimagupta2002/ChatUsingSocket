
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager 

class CustomUserManager(BaseUserManager):
    def create_customer(self, user_type, phone_number ,password):
        if not phone_number:
            raise ValueError('The Phone Number must be set')
        
        user = self.model(
                user_type=user_type,
                phone_number=phone_number
            )
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, user_type, phone_number, password):
        """
        Creates and saves a superuser with the given email, name, phone_number, and password.
        """
        user = self.model(
            user_type=user_type,
            phone_number=phone_number
        )
        user.full_name='Admin'
        user.email='admin@gmail.com'
        user.set_password(password)
        user.is_admin = True
        user.is_superuser = True
        user.save(using=self._db)
        return user

USER_TYPE_CUSTOMER = 'Customer'
USER_TYPE_ADMIN = 'Admin'
USER_TYPE_CHOICES = [
    (USER_TYPE_CUSTOMER, 'Customer'),
    (USER_TYPE_ADMIN, 'Admin')
]
# Custom User Model
class User(AbstractBaseUser):
    full_name = models.CharField(max_length=50,null=True,blank=True)
    email = models.EmailField(verbose_name='Email', max_length=255, unique=True, null=True, blank=True)
    image = models.FileField(null=True, blank=True,upload_to='media')
    phone_number = models.CharField(max_length=15, unique=True)
    user_type = models.CharField(max_length=250, choices=USER_TYPE_CHOICES)
    is_admin = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = CustomUserManager()
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['user_type']

    def __str__(self):
        return self.phone_number  

    def has_perm(self, perm, obj=None):
        return self.is_admin

    def has_module_perms(self, app_label):
        return True
    
    @property
    def is_staff(self):
        return self.is_admin
    
class ChatWithInterviewer(models.Model):
    groupname = models.CharField(max_length=225,null=True,blank=True)
    receiver = models.ForeignKey(User, on_delete=models.CASCADE,related_name='chat_as_user')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_as_sender' )
    is_delete=models.BooleanField(default=False)
    message=models.CharField(max_length=900,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
