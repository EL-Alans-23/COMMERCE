from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Bid, Comment, Listing

User = get_user_model()


class AuctionViewsTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="test12345")
        self.bidder = User.objects.create_user(username="bidder", password="test12345")
        self.listing = Listing.objects.create(
            title="Laptop",
            description="Buen estado",
            starting_bid=Decimal("10.00"),
            owner=self.owner,
        )

    def test_add_bid_uses_bidder_field(self):
        self.client.login(username="bidder", password="test12345")
        response = self.client.post(reverse("bid", args=[self.listing.id]), {
            "amount": "15.00"
        })

        self.assertRedirects(response, reverse("listing", args=[self.listing.id]))
        bid = Bid.objects.get(listing=self.listing)
        self.assertEqual(bid.bidder, self.bidder)
        self.assertEqual(bid.amount, Decimal("15.00"))

    def test_add_comment_uses_author_and_content_fields(self):
        self.client.login(username="bidder", password="test12345")
        response = self.client.post(reverse("comment", args=[self.listing.id]), {
            "comment": "Muy buen producto"
        })

        self.assertRedirects(response, reverse("listing", args=[self.listing.id]))
        comment = Comment.objects.get(listing=self.listing)
        self.assertEqual(comment.author, self.bidder)
        self.assertEqual(comment.content, "Muy buen producto")

    def test_toggle_watchlist_adds_listing(self):
        self.client.login(username="bidder", password="test12345")
        response = self.client.post(reverse("toggle_watchlist", args=[self.listing.id]))

        self.assertRedirects(response, reverse("listing", args=[self.listing.id]))
        self.assertIn(self.listing, self.bidder.watchlist.all())
