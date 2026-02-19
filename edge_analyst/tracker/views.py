import json  # usde for parsing imcomming JSON request body
from django.http import JsonResponse, HttpResponse  # JsonResponse → Returns a response in JSON format, HttpResponse → Returns raw HTTP content (like JavaScript).
from django.shortcuts import render  # used for rendering HTML templates
from django.views.decorators.csrf import csrf_exempt  #Disables CSRF protection for a specific view. Needed here because requests are coming from JavaScript (not Django forms).
from .models import PageView, Event
from django.db.models import Count # used for counting the number of records in a queryset

@csrf_exempt  # disables CSRF verification.
def collect(request):
    if request.method == "POST":
        data = json.loads(request.body)  # Reads raw request body and converts JSON sting into python dictionary

        session_id = data.get("session_id")
        event_type = data.get("type")

        if event_type == "pageview":
            PageView.objects.create(    # Creates a new record in the PageView database table.
                url=data.get("url"),
                path=data.get("path"),
                referrer=data.get("path"),
                user_agent=request.META.get("HTTP_USER_AGENT"),  # Gets browser/device info from request headers.
                ip=request.META.get("REMOTE_ADDR"),
                session_id=session_id,
            )
        
        elif event_type == "event":
            Event.objects.create(   # Creates a new record in the Event database table.
                event_name=data.get("event_name"),
                payload_json=data.get("payload", {}),   # Stores additional event data. Defaults to empty dictionary if none provided.
                session_id=session_id,
            )
        
        return JsonResponse({"status": "OK"})
    
    return JsonResponse({"error": "Invalid request method"}, status=400)



def gtag_js(request):   # This view dynamically serves a JavaScript tracking file.

    # This starts something called an Immediately Invoked Function Expression (IIFE). 
    # An IIFE is a JavaScript function that runs as soon as it is defined. It helps to create a private scope for variables and avoid polluting the global namespace.
    # The function takes the global window object (w), the document object (d), and the URL of the tracking endpoint (u) as parameters.

#     Normal function

#     function hello() {
#     console.log("Hi");
# }

# hello();  // You must call it manually

# IIFE version:

# (function() {
#     console.log("Hi");
# })();

# The function has no name. It is wrapped in parentheses. It ends with () → which immediately executes it

# (function() {

# JavaScript sees:

# function() → function definition

# But JavaScript normally expects function declarations to have a name.

# By wrapping it in parentheses:

# ( function() { ... } )

# You turn it into a function expression instead of a function declaration.

# Then you immediately call it:

# """ """  => This is called a triple-quoted string. It allows you to write multi-line strings.

# window.trackEvent = function(eventName, payload) {    ===> This defines a global function called trackEvent that can be called from anywhere in the web page. It takes an event name and a payload (additional data) as parameters, and sends this information to the tracking endpoint using the send function defined earlier in the IIFE.

    js = """
(function(){
    const ENDPOINT = "http://127.0.0.1:8000/collect/";

    function getSessionId() {
        let sid = localStorage.getItem("ea_session_id");
        if (!sid) {
            sid = crypto.randomUUID();
            localStorage.setItem("ea_session_id", sid);
        }
        return sid;
    }

    function send(data) {
        fetch(ENDPOINT, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });
    }

    function trackPageView() {
        send({
            type: "pageview",
            url: window.location.href,
            path: window.location.pathname,
            referrer: document.referrer,
            session_id: getSessionId()
        });
    }

    window.trackEvent = function(eventName, payload) {
        send({
            type: "event",
            event_name: eventName,
            payload: payload || {},
            session_id: getSessionId()
        });
    };

    trackPageView();
})();
"""
    return HttpResponse(js, content_type="application/javascript")   # Sends JS code as response. Browser interprets it as JavaScript.



def dashboard(request):
    total_pageviews = PageView.objects.count()
    pageviews_per_url = (
        PageView.objects.values("path")
        .annotate(count=Count("id"))
        .order_by("-count")
    )
    recent_events = Event.objects.order_by("-timestamp")[:10]

    return render(request, "dashboard.html", {
        "total_pageviews": total_pageviews,
        "pageviews_per_url": pageviews_per_url,
        "recent_events": recent_events,
    })