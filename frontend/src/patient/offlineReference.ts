// Tab-local only. There is deliberately no service worker, durable storage or mutation queue.
export const REFERENCE_TTL_MS = 15 * 60 * 1000;
const MAX_AUDIO_BYTES = 8 * 1024 * 1024;

export class OfflineReference {
  private version = '';
  private approvedAt = 0;
  private clips = new Map<string, Blob>();

  update(version: string, now = Date.now()) {
    if (version !== this.version) this.clear();
    this.version = version;
    this.approvedAt = now;
  }

  available(version: string, now = Date.now()) {
    return Boolean(version && version === this.version && now >= this.approvedAt && now - this.approvedAt < REFERENCE_TTL_MS);
  }

  rememberClip(version: string, id: string, clip: Blob, now = Date.now()) {
    if (!this.available(version, now) || clip.size === 0 || clip.size > MAX_AUDIO_BYTES || !/^audio\/(wav|wave|x-wav)$/i.test(clip.type)) return;
    const bytes = [...this.clips.entries()].reduce((total, [key, value]) => key === id ? total : total + value.size, 0);
    if (bytes + clip.size <= MAX_AUDIO_BYTES) this.clips.set(id, clip);
  }

  clip(version: string, id: string, now = Date.now()) {
    return this.available(version, now) ? this.clips.get(id) : undefined;
  }

  clear() {
    this.version = '';
    this.approvedAt = 0;
    this.clips.clear();
  }
}
