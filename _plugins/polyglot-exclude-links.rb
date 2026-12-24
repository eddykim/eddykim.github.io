#!/usr/bin/env ruby
#
# 영문(/en/) 페이지의 내부 링크가 한국어 페이지로 새지 않게 한다.
#
# polyglot 은 링크에 /en 을 붙일 때 _config.yml 의 exclude(빌드에서 뺄 파일) 목록을 링크 주소에도
# 적용한다. 그래서 레포의 tools 폴더를 빼는 규칙이 사이트의 /tools/ 링크까지 막았고, "*.pdf" 는
# 같은 줄 뒤쪽 어디든 .pdf 가 있으면 앞의 링크를 모두 막아 영문 글 5편의 메뉴가 한국어로 갔다
# (2026-12-24). 링크를 고칠 때는 언어별로 복제하지 않는 경로(exclude_from_localization)만 뺀다.
# 빌드에서 파일을 빼는 exclude 자체는 그대로다.

module PolyglotExcludeLinks
  def relative_url_regex(disabled = false)
    with_link_exclude { super }
  end

  def absolute_url_regex(url, disabled = false)
    with_link_exclude { super }
  end

  private

  def with_link_exclude
    original = @exclude
    @exclude = @exclude_from_localization || []
    yield
  ensure
    @exclude = original
  end
end

Jekyll::Site.prepend(PolyglotExcludeLinks)
