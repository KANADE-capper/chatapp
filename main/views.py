from django.shortcuts import render

# Create your views here.

from django.contrib import auth
from django.urls import reverse_lazy 
from django.shortcuts import redirect
from . forms import SignUpForm
from django.contrib.auth import views as auth_views
from .forms import (LoginForm,
                    SignUpForm,
                    TalkForm,
                    UsernameChangeForm,
                    EmailChangeForm,
                    FriendsSearchForm,)
from .models import User,Talk
from django.db.models import Q
from django.shortcuts import get_object_or_404

from django.contrib.auth.decorators import login_required
from django.db.models import Max
from django.db.models.functions import Greatest,Coalesce
from django.views.generic.base import TemplateView
from django.views.generic.edit import UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.list import ListView
from .forms import IconChangeForm


def index(request):
    return render(request, "main/index.html")


def signup(request):
    if request.method == "GET":
        form = SignUpForm()
    elif request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            # モデルフォームは form の値を models にそのまま格納できる
            # save() メソッドがあるので便利
            form.save()

            # フォームから username と password を読み取る
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password1"]

            user = auth.authenticate(username=username, password=password)

           
            if user:
               
                auth.login(request, user)

            return redirect("index")

    context = {"form": form}
    return render(request, "main/signup.html", context)

# def login(request):
#     return render(request,"main/index.html")


class LoginView(auth_views.LoginView):
    authentication_form=LoginForm
    template_name="main/login.html"
    

class FriendsView(LoginRequiredMixin,ListView,):
    template_name = "main/friends.html"
    context_object_name = "friends"
    paginate_by = 4905

    def get_queryset(self):
        friends=User.objects.exclude(id=self.request.user.id).annotate(
            sent_talk__time__max=Max(
                "sent_talk__time", filter=Q(sent_talk__receiver=self.request.user)
            ),
            received_talk__time__max=Max(
                "received_talk__time", filter=Q(received_talk__sender=self.request.user)
            ),
            time_max=Greatest(
                "sent_talk__time__max","received_talk__time__max"
            ),
            last_talk_time=Coalesce(
                "time_max","sent_talk__time__max","received_talk__time__max"
            ),
        ).order_by("-last_talk_time")
        form = FriendsSearchForm(self.request.GET)
        if form.is_valid():
            keyword = form.cleaned_data["keyword"]
            keywords = keyword.split()
            query = Q()
            for kw in keywords:
                query |=Q(username__icontains=kw)
            friends = friends.filter(query)       
        return friends
  
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = FriendsSearchForm(self.request.GET)
        form = FriendsSearchForm(self.request.GET)
        if form.is_valid():
            context["keyword"] = form.cleaned_data["keyword"]
        return context


class SettingsView(LoginRequiredMixin,TemplateView):
    template_name = "main/settings.html"




@login_required
def talk_room(request,user_id):
    friend=get_object_or_404(User,id=user_id)
    talks = Talk.objects.filter(
        Q(sender=request.user,receiver=friend)
        | Q(sender=friend, receiver=request.user)
    ).order_by("time")
    if request.method == "GET":
        form = TalkForm()
    elif request.method == "POST":
        form = TalkForm(request.POST)
        if form.is_valid():

            new_talk=form.save(commit=False)
            new_talk.sender=request.user
            new_talk.receiver=friend
            new_talk.save()
            return redirect("talk_room",user_id)

    context={
        "friend": friend,
        "talks": talks,
        "form": form,
    }
    return render(request,"main/talk_room.html",context)

@login_required
def icon_change(request):
    if request.method == "GET":
        form = IconChangeForm(instance=request.user)
    elif request.method == "POST":
        form = IconChangeForm(
            request.POST, request.FILES, instance=request.user
        )
        if form.is_valid():
            form.save()
            return redirect("icon_change_done")
        
    context = {
        "form":form,
    }
    return render(request, "main/icon_change.html",context)


@login_required
def icon_change_done(request):
    return render(request, "main/icon_change_done.html")


@login_required
def username_change(request):
    if request.method == "GET":
        form = UsernameChangeForm(instance=request.user)
    elif request.method == "POST":
        form = UsernameChangeForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("username_change_done")

    context = {"form": form}
    return render(request, "main/username_change.html", context)



class UsernameChangeView(LoginRequiredMixin,UpdateView):
    form_class = UsernameChangeForm
    model = User
    success_url = reverse_lazy("username_change_done")
    template_name="main/username_change.html"

    def get_object(self):
        return self.request.user



class UsernameChangeDoneView(LoginRequiredMixin,TemplateView):
    template_name="main/username_change_done.html"



@login_required
def email_change(request):
    if request.method == "GET":
        form = EmailChangeForm(instance=request.user)
    elif request.method == "POST":
        form = EmailChangeForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("email_change_done")

    context = {"form": form}
    return render(request, "main/email_change.html", context)

class EmailChangeView(LoginRequiredMixin,UpdateView):
    form_class = EmailChangeForm
    model = User
    success_url = reverse_lazy("email_change_done")
    template_name="main/email_change.html"

    def get_object(self):
        return self.request.user




class EmailChangeDoneView(LoginRequiredMixin,TemplateView):
    template_name="main/email_change_done.html"



class PasswordChangeView(auth_views.PasswordChangeView):
    """Django 組み込みパスワード変更ビュー

    template_name : 表示するテンプレート
    success_url : 処理が成功した時のリダイレクト先
    """

    template_name = "main/password_change.html"
    success_url = reverse_lazy("password_change_done")


class PasswordChangeDoneView(auth_views.PasswordChangeDoneView):
    """Django 標準パスワード変更ビュー"""

    template_name = "main/password_change_done.html"    

class LogoutView(auth_views.LogoutView):
    pass

