
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),

    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register, name="register"),

    path("create/", views.create_listing, name="create"),
    path("listing/<int:id>/", views.listing_page, name="listing"),
    path("bid/<int:id>/", views.add_bid, name="bid"),
    path("comment/<int:id>/", views.add_comment, name="comment"),

    path("watchlist/", views.watchlist_page, name="watchlist"),
    path("watchlist/<int:id>/", views.toggle_watchlist, name="toggle_watchlist"),

    path("categories/", views.categories_page, name="categories"),
    path("category/<int:id>/", views.category_listings, name="category_listings"),

    path("close/<int:id>/", views.close_auction, name="close"),
]




