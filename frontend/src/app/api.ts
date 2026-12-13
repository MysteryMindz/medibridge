export async function api<T>(path: string, token: string, method = 'GET', body?: unknown): Promise<T> {
  const response = await fetch(`/api/v1${path}`, {method, headers: {'Content-Type':'application/json', Authorization:`Bearer ${token}`}, body: body === undefined ? undefined : JSON.stringify(body)});
  const value = await response.json();
  if (!response.ok) throw new Error(`${value.code ?? 'REQUEST_FAILED'}${value.details?.length ? ': '+value.details.join(', ') : ''}`);
  return value.data as T;
}
