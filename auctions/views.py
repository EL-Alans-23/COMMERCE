from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db import IntegrityError

from .models import Listing, Bid, Comment, Category
from .forms import ListingForm

User = get_user_model()


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("index")
        return render(request, "auctions/login.html", {
            "message": "Nombre de usuario o contraseña incorrectos."
        })

    return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return redirect("index")


def register(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirmation = request.POST.get("confirmation", "")

        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Las contraseñas deben coincidir."
            })

        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Ese nombre de usuario ya existe."
            })

        login(request, user)
        return redirect("index")

    return render(request, "auctions/register.html")


def index(request):
    listings = Listing.objects.filter(active=True)
    return render(request, "auctions/index.html", {
        "listings": listings
    })


@login_required
def create_listing(request):
    if request.method == "POST":
        form = ListingForm(request.POST)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            messages.success(request, "La subasta fue creada correctamente.")
            return redirect("listing", id=listing.id)
    else:
        form = ListingForm()

    return render(request, "auctions/create.html", {"form": form})


def listing_page(request, id):
    listing = get_object_or_404(Listing, pk=id)
    comments = listing.comments.select_related("author").order_by("-timestamp")
    bids = listing.bids.select_related("bidder")
    highest_bid = bids.order_by("-amount").first()
    is_watching = request.user.is_authenticated and listing.watchers.filter(pk=request.user.pk).exists()

    return render(request, "auctions/listing.html", {
        "listing": listing,
        "comments": comments,
        "highest_bid": highest_bid,
        "is_watching": is_watching,
    })


@login_required
def add_bid(request, id):
    if request.method != "POST":
        return redirect("listing", id=id)

    listing = get_object_or_404(Listing, pk=id)
    if not listing.active:
        messages.error(request, "No puedes ofertar en una subasta cerrada.")
        return redirect("listing", id=id)

    try:
        amount = Decimal(request.POST.get("amount", "").strip())
    except (InvalidOperation, AttributeError):
        messages.error(request, "Ingresa una oferta valida.")
        return redirect("listing", id=id)

    highest = listing.bids.order_by("-amount").first()
    min_bid = listing.starting_bid if not highest else highest.amount

    if amount > min_bid:
        Bid.objects.create(bidder=request.user, listing=listing, amount=amount)
        messages.success(request, "Tu oferta fue registrada.")
    else:
        messages.error(request, f"La oferta debe ser mayor a {min_bid}.")

    return redirect("listing", id=id)


@login_required
def add_comment(request, id):
    if request.method != "POST":
        return redirect("listing", id=id)

    listing = get_object_or_404(Listing, pk=id)
    text = request.POST.get("comment", "").strip()

    if text:
        Comment.objects.create(
            author=request.user,
            listing=listing,
            content=text
        )
        messages.success(request, "Comentario agregado.")
    else:
        messages.error(request, "El comentario no puede estar vacio.")

    return redirect("listing", id=id)


@login_required
def toggle_watchlist(request, id):
    if request.method != "POST":
        return redirect("listing", id=id)

    listing = get_object_or_404(Listing, pk=id)

    if listing.watchers.filter(pk=request.user.pk).exists():
        listing.watchers.remove(request.user)
        messages.success(request, "Se elimino de tu watchlist.")
    else:
        listing.watchers.add(request.user)
        messages.success(request, "Se agrego a tu watchlist.")

    return redirect("listing", id=id)


@login_required
def watchlist_page(request):
    listings = request.user.watchlist.all()
    return render(request, "auctions/watchlist.html", {
        "listings": listings
    })


def categories_page(request):
    categories = Category.objects.all()
    return render(request, "auctions/categories.html", {
        "categories": categories
    })


@login_required
def close_auction(request, id):
    if request.method != "POST":
        return redirect("listing", id=id)

    listing = get_object_or_404(Listing, pk=id)

    if request.user == listing.owner:
        listing.active = False
        listing.save()
        messages.success(request, "La subasta fue cerrada.")
    else:
        messages.error(request, "Solo el propietario puede cerrar la subasta.")

    return redirect("listing", id=id)


def category_listings(request, id):
    category = get_object_or_404(Category, pk=id)
    listings = Listing.objects.filter(category=category, active=True)

    return render(request, "auctions/category_listings.html", {
        "category": category,
        "listings": listings
    })
