<script>
document.addEventListener("DOMContentLoaded", () => {
  const isFavoritesPage = document.body.dataset.page === "favorites";
  document.querySelectorAll(".project-fav-icon").forEach(button => {
    button.addEventListener("click", async event => {
      event.preventDefault();
      if (button.disabled) return;
      button.disabled = true;
      try {
        const response = await fetch(`/projects/${button.dataset.projectId}/toggle-favorite/`, {
          method: "POST",
          headers: {"X-CSRFToken": window.getCookie("csrftoken")}
        });
        if (!response.ok) throw new Error("Не удалось обновить избранное");
        const data = await response.json();
        if (isFavoritesPage && !data.favorited) {
          button.closest(".project-card").remove();
          if (!document.querySelector(".projects-grid .project-card")) {
            window.location.reload();
          }
        } else {
          button.classList.toggle("favorite", data.favorited);
          button.classList.toggle("not-favorite", !data.favorited);
          button.dataset.fav = String(data.favorited);
          button.title = data.favorited ? "Удалить из избранного" : "Добавить в избранное";
        }
      } catch (error) {
        window.toast("Ошибка при обновлении избранного", {type: "error"});
      } finally {
        button.disabled = false;
      }
    });
  });
});
</script>
