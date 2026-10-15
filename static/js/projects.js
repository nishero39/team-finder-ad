document.addEventListener("DOMContentLoaded", () => {
  async function postProjectAction(url) {
    const response = await fetch(url, {
      method: "POST",
      headers: {"X-CSRFToken": window.getCookie("csrftoken")}
    });
    const data = await response.json();
    if (!response.ok || data.status !== "ok") {
      throw new Error(data.message || "Не удалось выполнить действие");
    }
    return data;
  }

  const completeButton = document.getElementById("complete-project-btn");
  if (completeButton) {
    completeButton.addEventListener("click", async () => {
      if (completeButton.disabled) return;
      completeButton.disabled = true;
      try {
        await postProjectAction(`/projects/${completeButton.dataset.id}/complete/`);
        document.querySelector(".project-status-black").textContent = "Закрыт";
        completeButton.remove();
        window.toast("Проект завершён");
      } catch (error) {
        window.toast(error.message, {type: "error"});
      } finally {
        completeButton.disabled = false;
      }
    });
  }

  const button = document.getElementById("participate-btn");
  const list = document.getElementById("participants-list");
  const count = document.getElementById("participants-count");
  if (button && list && count) {
    button.addEventListener("click", async () => {
      if (button.disabled) return;
      button.disabled = true;
      try {
        const data = await postProjectAction(`/projects/${button.dataset.project}/toggle-participate/`);
        const userId = button.dataset.userId;
        const existing = document.getElementById(`participant-${userId}`);
        if (existing) existing.remove();
        if (data.participant) {
          const empty = document.getElementById("no-participants");
          if (empty) empty.remove();
          const link = document.createElement("a");
          link.href = `/users/${userId}/`;
          link.id = `participant-${userId}`;
          link.innerHTML = `
            <div class="participant-item">
              <img class="participant-avatar" alt="Аватар">
              <div class="participant-info">
                <span class="participant-name"></span>
                <span class="participant-role">Участник</span>
              </div>
            </div>`;
          link.querySelector("img").src = button.dataset.userAvatar;
          link.querySelector(".participant-name").textContent = button.dataset.userName;
          list.appendChild(link);
        }
        button.textContent = data.participant ? "Отказаться от участия" : "Участвовать";
        count.textContent = data.participants_count;
      } catch (error) {
        window.toast(error.message, {type: "error"});
      } finally {
        button.disabled = false;
      }
    });
  }
});
