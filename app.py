from flask import Flask, render_template, jsonify, request
from datetime import datetime, timedelta
import random
import os

app = Flask(__name__)

# --- Mock data ---

SENT_HISTORY = [
    {
        "id": 1,
        "headline": "Election results: Labour wins historic majority",
        "body": "The Labour Party has secured a decisive majority in the general election.",
        "category": "Breaking News",
        "time": "14:32",
        "date": "Today",
        "segments": ["UK", "Global"],
        "channels": ["push"],
        "system": "MSS",
        "timing": "immediate",
        "status": "sent",
        "reach": "4.2M",
        "opens": "1.3M",
        "open_rate": "31%",
    },
    {
        "id": 2,
        "headline": "Markets update: FTSE 100 rises 2.3% on positive data",
        "body": "London markets rallied strongly on upbeat employment figures.",
        "category": "Markets",
        "time": "13:15",
        "date": "Today",
        "segments": ["UK", "Europe"],
        "channels": ["push", "newsletter"],
        "system": "MSS + Braze",
        "timing": "immediate",
        "status": "sent",
        "reach": "2.1M",
        "opens": "680K",
        "open_rate": "32%",
    },
    {
        "id": 3,
        "headline": "Your weekend reads: Top 10 stories",
        "body": "The stories that defined the week — curated by our editors.",
        "category": "Newsletter",
        "time": "09:00",
        "date": "Today",
        "segments": ["Global"],
        "channels": ["newsletter"],
        "system": "Braze",
        "timing": "scheduled",
        "status": "sent",
        "reach": "890K",
        "opens": "249K",
        "open_rate": "28%",
    },
    {
        "id": 4,
        "headline": "US jobs report beats all expectations",
        "body": "Unemployment falls to a 50-year low as hiring surpasses forecasts.",
        "category": "Business",
        "time": "08:00",
        "date": "Tomorrow",
        "segments": ["US", "Global"],
        "channels": ["push", "newsletter"],
        "system": "Braze (Intelligent Timing)",
        "timing": "intelligent",
        "status": "scheduled",
        "reach": "3.1M est.",
        "opens": "—",
        "open_rate": "~54% est.",
    },
    {
        "id": 5,
        "headline": "Champions League final: Real Madrid vs Arsenal",
        "body": "Tonight's showpiece event kicks off at 8pm BST.",
        "category": "Sport",
        "time": "17:45",
        "date": "Yesterday",
        "segments": ["UK", "Europe", "Global"],
        "channels": ["push"],
        "system": "MSS",
        "timing": "immediate",
        "status": "sent",
        "reach": "5.8M",
        "opens": "2.1M",
        "open_rate": "36%",
    },
]

ANALYTICS = {
    "today": {
        "alerts_sent": 12,
        "total_reach": "8.4M",
        "avg_open_rate_push": "34%",
        "intelligent_timing_uplift": "+23%",
        "channels": [
            {"name": "Push (MSS)", "alerts": 8, "reach": "6.2M", "open_rate": "31%", "system": "MSS"},
            {"name": "Push — Intelligent Timing", "alerts": 2, "reach": "1.4M", "open_rate": "54%", "system": "Braze"},
            {"name": "Newsletter", "alerts": 2, "reach": "890K", "open_rate": "28%", "system": "Braze"},
        ],
        "segments": [
            {"name": "Global", "alerts": 6, "reach": "3.1M"},
            {"name": "UK", "alerts": 5, "reach": "2.8M"},
            {"name": "US", "alerts": 3, "reach": "1.9M"},
            {"name": "Europe", "alerts": 2, "reach": "980K"},
            {"name": "Australia", "alerts": 1, "reach": "340K"},
        ],
    }
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/history")
def history():
    return jsonify(SENT_HISTORY)


@app.route("/api/analytics")
def analytics():
    return jsonify(ANALYTICS)


@app.route("/api/send", methods=["POST"])
def send_alert():
    data = request.json
    headline = data.get("headline", "")
    channels = data.get("channels", [])
    segments = data.get("segments", [])
    timing = data.get("timing", "immediate")
    category = data.get("category", "Breaking News")

    # Determine routing
    routing = []
    if "push" in channels:
        if timing == "intelligent":
            routing.append({
                "channel": "Push Notification (iOS & Android)",
                "via": "Braze",
                "detail": "Intelligent Timing — each user receives at their optimal engagement window",
                "color": "purple",
            })
        else:
            routing.append({
                "channel": "Push Notification (iOS & Android)",
                "via": "MSS",
                "detail": "Breaking News System — high-throughput direct delivery",
                "color": "red",
            })
    if "newsletter" in channels:
        routing.append({
            "channel": "Newsletter (Email)",
            "via": "Braze",
            "detail": "Email campaign via Braze",
            "color": "blue",
        })
    if "social" in channels:
        routing.append({
            "channel": "Social Media",
            "via": "Coming Soon",
            "detail": "Social integration planned",
            "color": "gray",
        })

    # Estimated reach (mock)
    reach_map = {
        "UK": 2800000, "US": 1900000, "Australia": 340000,
        "Europe": 980000, "Global": 6200000
    }
    total_reach = sum(reach_map.get(s, 0) for s in segments)
    if total_reach > 6200000:
        total_reach = 6200000  # cap at global

    return jsonify({
        "success": True,
        "alert_id": f"ALT-{random.randint(10000, 99999)}",
        "headline": headline,
        "routing": routing,
        "segments": segments,
        "timing": timing,
        "category": category,
        "estimated_reach": f"{total_reach / 1000000:.1f}M" if total_reach >= 1000000 else f"{total_reach // 1000}K",
        "dispatched_at": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/generate-social", methods=["POST"])
def generate_social():
    data = request.json
    headline = data.get("headline", "")
    body = data.get("body", "")
    category = data.get("category", "Breaking News")
    url = data.get("url", "https://theguardian.com")
    short_url = url if url else "https://theguardian.com"

    HASHTAGS = {
        "Breaking News":  ["#BreakingNews", "#NewsAlert"],
        "Politics":       ["#Politics", "#UKPolitics"],
        "Business":       ["#Business", "#Economy"],
        "Markets":        ["#Markets", "#Finance"],
        "Sport":          ["#Sport", "#Football"],
        "Technology":     ["#Tech", "#AI"],
        "Entertainment":  ["#Entertainment", "#Culture"],
        "Science":        ["#Science", "#Research"],
        "Health":         ["#Health", "#NHS"],
        "Weather":        ["#Weather", "#UKWeather"],
        "Newsletter":     ["#TheGuardian", "#News"],
    }
    IG_EMOJIS = {
        "Breaking News": "🚨", "Politics": "🏛️", "Business": "📈",
        "Markets": "💹", "Sport": "⚽", "Technology": "💻",
        "Entertainment": "🎭", "Science": "🔬", "Health": "🏥",
        "Weather": "🌤️", "Newsletter": "📰",
    }

    tags = HASHTAGS.get(category, ["#TheGuardian", "#News"])
    tag_str = " ".join(tags)
    emoji = IG_EMOJIS.get(category, "📰")

    # Twitter/X — max 280 chars
    twitter_draft = f"{headline} {tag_str} {short_url}"
    if len(twitter_draft) > 280:
        budget = 280 - len(f" {tag_str} {short_url}") - 1
        twitter_text = f"{headline[:budget]}… {tag_str} {short_url}"
    else:
        twitter_text = twitter_draft

    # Facebook — richer, fuller
    breaking_prefix = "🚨 BREAKING: " if category == "Breaking News" else ""
    body_excerpt = f"\n\n{body[:220]}{'…' if len(body) > 220 else ''}" if body else ""
    facebook_text = (
        f"{breaking_prefix}{headline}{body_excerpt}"
        f"\n\n🔗 Read the full story: {short_url}"
    )

    # Instagram — emoji-led, hashtag-heavy
    ig_body = (
        body[:160] + ("…" if len(body) > 160 else "")
        if body else "Tap the link in our bio to read the full story."
    )
    ig_hashtags = " ".join(tags + ["#TheGuardian", "#Journalism", "#News"])
    instagram_text = (
        f"{emoji} {headline}\n\n"
        f"{ig_body}\n\n"
        f"{ig_hashtags}"
    )

    return jsonify({
        "twitter":   twitter_text,
        "facebook":  facebook_text,
        "instagram": instagram_text,
        "char_counts": {
            "twitter":   len(twitter_text),
            "facebook":  len(facebook_text),
            "instagram": len(instagram_text),
        }
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    app.run(host="0.0.0.0", port=port)
