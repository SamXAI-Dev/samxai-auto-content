<?php
require __DIR__ . '/config.php';
function h($v) { return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }
$ch = curl_init(SAMXAI_API_URL . '/api/videos');
curl_setopt_array($ch, [
  CURLOPT_RETURNTRANSFER => true,
  CURLOPT_TIMEOUT => 15,
  CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . SAMXAI_API_TOKEN, 'Accept: application/json']
]);
$body = curl_exec($ch);
$code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error = curl_error($ch);
curl_close($ch);
$videos = [];
if ($body !== false && $code >= 200 && $code < 300) {
  $videos = json_decode($body, true) ?: [];
}
?>
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SAMXAI Creator Dashboard</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#08101f;color:#edf4ff;font:16px system-ui;padding:22px}
main{max-width:900px;margin:auto}.muted{color:#9db0c9}.card{background:#121f34;border:1px solid #263d5d;border-radius:16px;padding:18px;margin:12px 0}
h1{font-size:25px}.tag{display:inline-block;padding:5px 9px;border-radius:20px;background:#1c4668;color:#bfeaff;font-size:12px}
a{color:#83d7ff;overflow-wrap:anywhere}.small{font-size:13px}
</style></head><body><main>
<h1>SAMXAI DEVELOPER — Creator Dashboard</h1>
<p class="muted">Draft review status. Social publishing is not enabled in this starter package.</p>
<?php if ($body === false || $code < 200 || $code >= 300): ?>
<div class="card">Could not load drafts. HTTP <?=h($code)?> <?=h($error)?></div>
<?php elseif (!$videos): ?>
<div class="card">No drafts yet. Run the GitHub Actions workflow to generate the first video.</div>
<?php else: foreach ($videos as $v): ?>
<div class="card">
  <span class="tag"><?=h($v['status'] ?? 'draft')?></span>
  <h2><?=h($v['title'] ?? 'Untitled draft')?></h2>
  <p><?=h($v['caption'] ?? '')?></p>
  <?php if (!empty($v['video_url'])): ?><p><a href="<?=h($v['video_url'])?>" target="_blank" rel="noopener">Open video</a></p><?php endif; ?>
  <p class="small muted">Created: <?=h($v['created_at'] ?? '')?> · Scheduled: <?=h($v['scheduled_at'] ?? 'Not scheduled')?></p>
</div>
<?php endforeach; endif; ?>
</main></body></html>
