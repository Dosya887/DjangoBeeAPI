from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Post, Comment, Like
from .serializers import PostSerializer, CommentSerializer


# Вспомогательные функции
def search_posts(posts, query=None, author_id=None):
    result = posts
    if query:
        result = [p for p in result if query.lower() in p.title.lower()]
    if author_id is not None:
        result = [p for p in result if p.author.id == author_id]
    return result


def paginate(items, page=1, page_size=5):
    start = (page - 1) * page_size
    end = start + page_size
    return items[start:end]


def sort_posts(posts, sort_by="date_desc"):
    if sort_by == "likes_desc":
        return sorted(posts, key=lambda p: p.likes_count, reverse=True)
    elif sort_by == "date_asc":
        return sorted(posts, key=lambda p: p.created_at)
    else:
        return sorted(posts, key=lambda p: p.created_at, reverse=True)


# Посты
class PostsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        posts = list(Post.objects.all())
        query = request.GET.get("query")
        author_id = request.GET.get("author_id")
        sort_by = request.GET.get("sort_by", "date_desc")
        page = int(request.GET.get("page", 1))
        page_size = int(request.GET.get("page_size", 5))
        if author_id:
            author_id = int(author_id)

        posts = search_posts(posts, query=query, author_id=author_id)
        posts = sort_posts(posts, sort_by=sort_by)
        paged = paginate(posts, page=page, page_size=page_size)
        serializer = PostSerializer(paged, many=True)
        return Response(serializer.data)

    def post(self, request):
        user = request.user
        title = request.data.get("title")
        content = request.data.get("content")  # поле из модели Post

        if not title or not content:
            return Response({"error": "Title и content обязательны"}, status=400)

        post = Post.objects.create(author=user, title=title, content=content)
        serializer = PostSerializer(post)
        return Response(serializer.data)


class SinglePostAPIView(APIView):

    def get(self, request, post_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            return Response({"error": "Пост не найден"}, status=404)
        return Response(PostSerializer(post).data)


class EditPostAPIView(APIView):

    def put(self, request):
        post_id = request.data.get("post_id")
        user_id = request.data.get("user_id")
        title = request.data.get("title")
        body = request.data.get("body")
        try:
            post = Post.objects.get(id=post_id, author_id=user_id)
        except Post.DoesNotExist:
            return Response({"error": "Пост не найден или нет прав"}, status=404)
        post.title = title
        post.body = body
        post.save()
        return Response(PostSerializer(post).data)


class DeletePostAPIView(APIView):

    def delete(self, request):
        post_id = request.data.get("post_id")
        user_id = request.data.get("user_id")
        try:
            post = Post.objects.get(id=post_id, author_id=user_id)
        except Post.DoesNotExist:
            return Response({"error": "Пост не найден или нет прав"}, status=404)
        post.delete()
        return Response({"ok": True})


class ArchivePostAPIView(APIView):

    def post(self, request):
        post_id = request.data.get("post_id")
        user_id = request.data.get("user_id")
        try:
            post = Post.objects.get(id=post_id, author_id=user_id)
        except Post.DoesNotExist:
            return Response({"error": "Пост не найден или нет прав"}, status=404)
        post.is_archived = True
        post.save()
        return Response({"ok": True})


class CommentsAPIView(APIView):

    def post(self, request):
        post_id = request.data.get("post_id")
        author_id = request.data.get("author_id")
        body = request.data.get("body")
        parent_id = request.data.get("parent_comment_id")
        comment = Comment.objects.create(post_id=post_id, author_id=author_id, body=body,
                                         parent_comment_id=parent_id)
        return Response(CommentSerializer(comment).data)

    def get(self, request):
        post_id = request.GET.get("post_id")
        if not post_id:
            return Response({"error": "post_id required"}, status=400)
        comments = Comment.objects.filter(post_id=int(post_id)).order_by("created_at")
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)


class LikesAPIView(APIView):

    def post(self, request):
        post_id = request.data.get("post_id")
        user_id = request.data.get("user_id")
        like, created = Like.objects.get_or_create(post_id=post_id, user_id=user_id)
        if not created:
            like.delete()  # убирает лайк если он уже есть
            return Response({"liked": False})
        return Response({"liked": True})
