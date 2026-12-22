"""校验评论内容，依赖 Pydantic，由评论接口调用。"""

from typing import Annotated
from pydantic import BaseModel, StringConstraints


class CommentForm(BaseModel):
    """只接受非空评论。"""

    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]
