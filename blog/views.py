
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.db.models import Q
from .models import Post, Comment, Like, Bookmark


def home(request):
    query = request.GET.get('q', '').strip()
    posts = Post.objects.all().order_by('-created_at')

    if query:
        posts = posts.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(author__username__icontains=query)
        )

    return render(request, 'blog/home.html', {
        'posts': posts,
        'query': query,
    })


@login_required
def create_post(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()

        if title and content:
            post = Post.objects.create(
                title=title,
                content=content,
                author=request.user
            )
            return redirect('post_detail', pk=post.pk)

    return render(request, 'blog/create_post.html')


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.all().order_by('-created_at')

    liked = False
    bookmarked = False

    if request.user.is_authenticated:
        liked = Like.objects.filter(
            post=post, user=request.user
        ).exists()

        bookmarked = Bookmark.objects.filter(
            post=post, user=request.user
        ).exists()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        content = request.POST.get('content', '').strip()

        if content:
            Comment.objects.create(
                post=post,
                author=request.user,
                content=content
            )

        return redirect('post_detail', pk=post.pk)

    return render(request, 'blog/post_detail.html', {
        'post': post,
        'comments': comments,
        'liked': liked,
        'bookmarked': bookmarked,
        'like_count': post.likes.count(),
    })


@login_required
def edit_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if comment.author != request.user:
        return HttpResponseForbidden("Bu izoh sizniki emas!")

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()

        if content:
            comment.content = content
            comment.save()

        return redirect('post_detail', pk=comment.post.pk)

    return render(request, 'blog/edit_comment.html', {
        'comment': comment
    })


@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if comment.author != request.user:
        return HttpResponseForbidden("Bu izoh sizniki emas!")

    if request.method == 'POST':
        post_pk = comment.post.pk
        comment.delete()
        return redirect('post_detail', pk=post_pk)

    return redirect('post_detail', pk=comment.post.pk)


@login_required
def toggle_like(request, pk):
    if request.method != 'POST':
        return redirect('home')

    post = get_object_or_404(Post, pk=pk)
    like = Like.objects.filter(post=post, user=request.user)

    if like.exists():
        like.delete()
    else:
        Like.objects.create(post=post, user=request.user)

    return redirect('post_detail', pk=post.pk)


@login_required
def toggle_bookmark(request, pk):
    if request.method != 'POST':
        return redirect('home')

    post = get_object_or_404(Post, pk=pk)
    bookmark = Bookmark.objects.filter(
        post=post, user=request.user
    )

    if bookmark.exists():
        bookmark.delete()
    else:
        Bookmark.objects.create(post=post, user=request.user)

    return redirect('post_detail', pk=post.pk)


@login_required
def saved_posts(request):
    bookmarks = Bookmark.objects.filter(
        user=request.user
    ).select_related('post', 'post__author').order_by('-created_at')

    return render(request, 'blog/saved_posts.html', {
        'bookmarks': bookmarks
    })


@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if post.author != request.user:
        return HttpResponseForbidden("Bu maqola sizniki emas!")

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()

        if title and content:
            post.title = title
            post.content = content
            post.save()
            return redirect('post_detail', pk=post.pk)

    return render(request, 'blog/edit_post.html', {'post': post})


@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if post.author != request.user:
        return HttpResponseForbidden("Bu maqola sizniki emas!")

    if request.method == 'POST':
        post.delete()
        return redirect('home')

    return redirect('post_detail', pk=post.pk)
