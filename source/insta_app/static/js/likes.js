const getCookie = (name) => {
    const match = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
    return match ? match.pop() : '';
};

const toggleLike = async (event, button) => {
    event.preventDefault();
    event.stopPropagation();

    const liked = button.dataset.liked === 'true';

    const response = await fetch(button.dataset.url, {
        method: liked ? 'DELETE' : 'POST',
        headers: {'X-CSRFToken': getCookie('csrftoken')},
    });
    if (!response.ok) {
        console.error('Like request failed:', response.status);
        return;
    }
    const data = await response.json();

    button.dataset.liked = data.liked ? 'true' : 'false';

    const icon = button.querySelector('i');
    icon.classList.toggle('bi-heart-fill', data.liked);
    icon.classList.toggle('bi-heart', !data.liked);
    icon.classList.toggle('text-danger', data.liked);
    icon.classList.toggle('text-body', !data.liked);

    const counter = button.closest('.like-wrapper').querySelector('.like-count');
    counter.textContent = data.likes_count;
};