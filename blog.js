const blogPosts = document.querySelector('#blog-posts');
const blogStatus = document.querySelector('#blog-status');

async function showBlogPosts() {
  try {
    // Read from the repository so feed updates do not require a Pages rebuild.
    const response = await fetch('https://raw.githubusercontent.com/hyewang5617/Portfolio/main/velog-posts.json');
    if (!response.ok) throw new Error('Blog feed unavailable');
    const posts = await response.json();
    for (const post of posts.slice(0, 4)) {
      const url = new URL(post.url);
      if (url.origin !== 'https://velog.io' || !url.pathname.startsWith('/@hyewang5617/')) continue;
      const card = document.createElement('a');
      card.className = 'project-card blog-card';
      card.href = url.href;
      if (post.image && post.image.startsWith('https://')) {
        const image = document.createElement('img');
        image.src = post.image;
        image.alt = '';
        image.loading = 'lazy';
        card.append(image);
      }
      const body = document.createElement('div');
      body.className = 'project-body';
      const title = document.createElement('h3');
      title.className = 'project-title';
      title.textContent = post.title;
      const summary = document.createElement('p');
      summary.textContent = post.summary;
      const date = document.createElement('time');
      date.dateTime = post.date;
      date.textContent = post.date;
      body.append(title, summary, date);
      card.append(body);
      blogPosts.append(card);
    }
    if (!blogPosts.childElementCount) blogStatus.textContent = '아직 표시할 공개 글이 없어요.';
  } catch {
    blogStatus.textContent = '최근 글을 불러오지 못했어요. Velog에서 글을 볼 수 있어요.';
  }
}

showBlogPosts();
