
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .forms import ScrapeURLForm
from .models import ScrapedPost
from .scraper import run_scraper


@require_http_methods(["GET", "POST"])
def index(request):

    form = ScrapeURLForm()
    result = None
    error = None

    if request.method == "POST":

        form = ScrapeURLForm(request.POST)

        if form.is_valid():

            url = form.cleaned_data["url"]

            try:

                result = run_scraper(url)

                post, created = ScrapedPost.objects.update_or_create(
                    url=result["url"],
                    defaults={
                        "slug": result["slug"],
                        "category": result["category"],
                        "title": result["title"],
                        "content": result["content"],
                    }
                )

            except Exception as e:

                error = str(e)

    posts = ScrapedPost.objects.all()[:20]

    context = {
        "form": form,
        "result": result,
        "error": error,
        "posts": posts,
    }

    return render(
        request,
        "scraper/index.html",
        context
    )
