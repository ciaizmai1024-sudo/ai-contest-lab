(() => {
  const form = document.querySelector('#package-upload');
  const status = document.querySelector('#package-status');
  const deleteStatus = document.querySelector('#package-delete-status');
  document.querySelectorAll('[data-delete-package]').forEach((button) => {
    button.addEventListener('click', async () => {
      if (!window.confirm('删除后将停止下发，选手已领取的文件会保留。确认删除？')) return;
      button.disabled = true;
      deleteStatus.textContent = '正在删除…';
      try {
        const query = new URLSearchParams({package_id: button.dataset.deletePackage});
        const response = await fetch(`${location.pathname}?${query}`, {
          method: 'DELETE', headers: {'X-CSRF-Token': form.dataset.csrf},
        });
        if (response.status === 204) { location.reload(); return; }
        const body = await response.json().catch(() => ({}));
        deleteStatus.textContent = typeof body.detail === 'string' ? body.detail : `删除失败（HTTP ${response.status}）。`;
      } catch (_) {
        deleteStatus.textContent = '连接中断，请刷新后重试。';
      } finally {
        button.disabled = false;
      }
    });
  });
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const file = form.elements.archive.files[0];
    if (!file || file.size > 512 * 1024 ** 2) {
      status.textContent = '请选择不超过 512 MiB 的 ZIP。';
      return;
    }
    const query = new URLSearchParams({title: form.elements.title.value, group: form.elements.group.value});
    const button = form.querySelector('button');
    button.disabled = true;
    status.textContent = '正在上传…';
    const upload = new XMLHttpRequest();
    upload.open('POST', `${location.pathname}?${query}`);
    upload.setRequestHeader('Content-Type', 'application/zip');
    upload.setRequestHeader('X-CSRF-Token', form.dataset.csrf);
    upload.upload.onprogress = (e) => {
      if (e.lengthComputable) status.textContent = `上传 ${Math.floor(100 * e.loaded / e.total)}%`;
    };
    upload.upload.onload = () => { status.textContent = '已上传，正在验证和解包…'; };
    upload.onloadend = () => {
      button.disabled = false;
      if (upload.status === 201) { location.reload(); return; }
      let detail;
      try { detail = JSON.parse(upload.responseText).detail; } catch (_) { /* proxy error */ }
      status.textContent = typeof detail === 'string' ? detail : `发布失败（HTTP ${upload.status}），请重新登录或检查文件大小。`;
    };
    upload.send(file);
  });
})();
