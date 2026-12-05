from datetime import datetime

import requests
from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date, parse_time
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import SavedEventForm
from .models import SavedEvent

BASE_URL = "https://app.ticketmaster.com/discovery/v2"



def best_image_url(images):
    if not images:
        return ""
    best = max(images, key=lambda image: image.get("width", 0) * image.get("height", 0))
    return best.get("url", "")


def parse_event(event):
    venues = event.get("_embedded", {}).get("venues") or [{}]
    venue = venues[0]
    start = event.get("dates", {}).get("start", {})

    local_date = start.get("localDate")
    local_time = start.get("localTime")

    city = venue.get("city", {}).get("name")
    state = venue.get("state", {}).get("name")

    return {
        "id": event.get("id", ""),
        "name": event.get("name", "Untitled event"),
        "url": event.get("url", ""),
        "image": best_image_url(event.get("images")),
        "venue_id": venue.get("id"),
        "venue": venue.get("name", "Venue TBA"),
        "address": venue.get("address", {}).get("line1", ""),
        "city_state": ", ".join(filter(None, [city, state])),
        "date": datetime.strptime(local_date, "%Y-%m-%d").date() if local_date else None,
        "time": datetime.strptime(local_time, "%H:%M:%S").time() if local_time else None,
    }


def error_message(status_code):
    if status_code == 401:
        return "The API key is invalid. Please check your Ticketmaster API key."
    if status_code == 429:
        return "Too many requests were sent. Please wait a moment and try again."
    return f"Something went wrong (error {status_code}). Please try again."


def ticketmaster_get(path, **params):
    params["apikey"] = settings.TICKETMASTER_API_KEY
    try:
        response = requests.get(f"{BASE_URL}/{path}", params=params, timeout=10)
    except requests.RequestException:
        return None, "Could not reach Ticketmaster. Please check your internet connection."
    if not response.ok:
        return None, error_message(response.status_code)
    return response.json(), None



def search(request):
    classification = request.GET.get("classification", "").strip()
    city = request.GET.get("city", "").strip()
    context = {"classification": classification, "city": city, "events": None, "error": None}

    if "classification" in request.GET or "city" in request.GET:
        if not classification:
            context["error"] = "Search term cannot be empty. Please enter a search term."
        elif not city:
            context["error"] = "City cannot be empty. Please enter a city."
        else:
            data, error = ticketmaster_get(
                "events.json", classificationName=classification, city=city, sort="date,asc"
            )
            if error:
                context["error"] = error
            else:
                raw_events = data.get("_embedded", {}).get("events", [])
                context["events"] = [parse_event(e) for e in raw_events]
                context["saved_ids"] = set(SavedEvent.objects.values_list("event_id", flat=True))

    return render(request, "search.html", context)


def venue_details(request, venue_id):
    data, error = ticketmaster_get(f"venues/{venue_id}.json")
    if error:
        return JsonResponse({"error": error}, status=502)
    return JsonResponse(data)



def safe_next(request, fallback):
    next_url = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return fallback


@require_POST
def saved_create(request):
    event_id = request.POST.get("event_id", "").strip()
    name = request.POST.get("name", "").strip()
    if not event_id or not name:
        messages.error(request, "That event could not be saved.")
        return redirect(safe_next(request, "events:search"))

    saved, created = SavedEvent.objects.get_or_create(
        event_id=event_id,
        defaults={
            "name": name[:255],
            "date": parse_date(request.POST.get("date", "")),
            "time": parse_time(request.POST.get("time", "")),
            "venue": request.POST.get("venue", "")[:255],
            "city_state": request.POST.get("city_state", "")[:255],
            "image_url": request.POST.get("image_url", "")[:500],
            "ticket_url": request.POST.get("ticket_url", "")[:500],
        },
    )
    if created:
        messages.success(request, f"Saved “{saved.name}” to your events.")
    else:
        messages.info(request, f"“{saved.name}” is already in your saved events.")
    return redirect(safe_next(request, "events:saved_list"))


def saved_list(request):
    status = request.GET.get("status", "")
    events = SavedEvent.objects.all()
    if status in dict(SavedEvent.STATUS_CHOICES):
        events = events.filter(status=status)
    return render(request, "saved_list.html", {
        "saved_events": events,
        "status": status,
        "status_choices": SavedEvent.STATUS_CHOICES,
        "total": SavedEvent.objects.count(),
    })


def saved_update(request, pk):
    saved = get_object_or_404(SavedEvent, pk=pk)
    if request.method == "POST":
        form = SavedEventForm(request.POST, instance=saved)
        if form.is_valid():
            form.save()
            messages.success(request, f"Updated “{saved.name}”.")
            return redirect("events:saved_list")
    else:
        form = SavedEventForm(instance=saved)
    return render(request, "saved_form.html", {"form": form, "saved": saved})


@require_POST
def saved_delete(request, pk):
    saved = get_object_or_404(SavedEvent, pk=pk)
    name = saved.name
    saved.delete()
    messages.success(request, f"Removed “{name}” from your saved events.")
    return redirect("events:saved_list")
