// Callers own their error messages. One pending read per timer, cancelled on unmount.
export function startVisiblePolling(read, delay) {
  const controller = new AbortController();
  let pending = false;
  const refresh = async () => {
    if (pending || document.hidden || controller.signal.aborted) return;
    pending = true;
    try {
      await read(controller.signal);
    } finally {
      pending = false;
    }
  };
  const timer = window.setInterval(refresh, delay);
  document.addEventListener('visibilitychange', refresh);
  refresh();
  return () => {
    controller.abort();
    window.clearInterval(timer);
    document.removeEventListener('visibilitychange', refresh);
  };
}

// A rate change is not a change to the user's account or presence. Keep the
// original array to avoid invalidating filtering, sorting and pagination.
export function mergePresence(users, counts) {
  let result = users;
  for (let i = 0; i < users.length; i++) {
    const row = users[i];
    const count = Number(counts[row.uuid]) || 0;
    if (Number(row.online_count || 0) === count && Boolean(row.is_online) === (count > 0)) continue;
    if (result === users) result = users.slice();
    result[i] = { ...row, online_count: count, is_online: count > 0 };
  }
  return result;
}
