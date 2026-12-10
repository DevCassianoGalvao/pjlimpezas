<?php
/**
 * PJ Limpezas — Painel de scripts de tráfego
 * Insere códigos (GTM, GA4, Meta Pixel etc.) no site estático sem mexer em código.
 * Ao salvar, os scripts são gravados entre os marcadores TRAFEGO-* do index.html e do 404.html.
 */
declare(strict_types=1);

session_name('pjadmin');
session_set_cookie_params([
    'lifetime' => 0, 'path' => '/admin/', 'httponly' => true, 'samesite' => 'Strict',
    'secure' => (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off'),
]);
session_start();

header('X-Frame-Options: DENY');
header('X-Content-Type-Options: nosniff');
header('X-Robots-Tag: noindex, nofollow');
header('Cache-Control: no-store');
header("Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");

const SLOTS = [
    'head'      => ['TRAFEGO-HEAD', 'Scripts no &lt;head&gt;', 'Cole aqui o código principal do Google Tag Manager, Google Analytics 4, Meta Pixel ou outra ferramenta que peça para ficar no &lt;head&gt;.'],
    'body_topo' => ['TRAFEGO-BODY-TOPO', 'Logo após a abertura do &lt;body&gt;', 'Use para o trecho &lt;noscript&gt; do Google Tag Manager ou códigos que pedem para ficar “logo após a tag body”.'],
    'body_fim'  => ['TRAFEGO-BODY-FIM', 'Antes do fechamento do &lt;/body&gt;', 'Scripts que podem carregar por último (chat, mapas de calor, conversões extras).'],
];
const MAX_TAM = 60000;          // caracteres por campo
const MAX_TENTATIVAS = 5;       // erros de senha antes do bloqueio
const BLOQUEIO_SEG = 900;       // 15 minutos
const MANTER_BACKUPS = 15;

$RAIZ = dirname(__DIR__);
$DADOS = __DIR__ . '/data';
$CONFIG = __DIR__ . '/config.php';
$PAGINAS = [$RAIZ . '/index.html', $RAIZ . '/404.html'];
if (!is_dir($DADOS)) { @mkdir($DADOS, 0750, true); }

function h(string $s): string { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); }
function ler_json(string $f, $padrao) { return is_file($f) ? (json_decode((string)file_get_contents($f), true) ?? $padrao) : $padrao; }
function gravar(string $f, string $conteudo): bool {
    $tmp = $f . '.tmp-' . bin2hex(random_bytes(4));
    if (file_put_contents($tmp, $conteudo, LOCK_EX) === false) { return false; }
    return rename($tmp, $f);
}
function csrf(): string { return $_SESSION['csrf'] ??= bin2hex(random_bytes(32)); }
function csrf_ok(): bool { return isset($_POST['csrf']) && hash_equals($_SESSION['csrf'] ?? '', (string)$_POST['csrf']); }

/** Substitui o conteúdo entre <!-- MARCA:INICIO --> e <!-- MARCA:FIM -->. */
function injetar(string $html, string $marca, string $codigo): ?string {
    $ini = "<!-- {$marca}:INICIO -->"; $fim = "<!-- {$marca}:FIM -->";
    $a = strpos($html, $ini); $b = strpos($html, $fim);
    if ($a === false || $b === false || $b < $a) { return null; }
    $miolo = trim($codigo) === '' ? "\n" : "\n" . trim($codigo) . "\n";
    return substr($html, 0, $a + strlen($ini)) . $miolo . substr($html, $b);
}

if (!is_file($CONFIG)) { http_response_code(503); exit('Painel sem configuração: envie o arquivo admin/config.php para o servidor.'); }
$cfg = require $CONFIG;
$msg = null; $erro = null;
$logado = !empty($_SESSION['ok']) && ($_SESSION['ip'] ?? '') === ($_SERVER['REMOTE_ADDR'] ?? '');

// ---------------------------------------------------------------- login
if (!$logado && ($_POST['acao'] ?? '') === 'entrar') {
    $tent = ler_json("$DADOS/tentativas.json", []);
    $ip = $_SERVER['REMOTE_ADDR'] ?? 'x';
    $t = $tent[$ip] ?? ['n' => 0, 'ate' => 0];
    if ($t['ate'] > time()) {
        $erro = 'Muitas tentativas. Tente de novo em alguns minutos.';
    } elseif (!csrf_ok()) {
        $erro = 'Sessão expirada. Recarregue a página.';
    } elseif (password_verify((string)($_POST['senha'] ?? ''), $cfg['senha_hash'])) {
        session_regenerate_id(true);
        $_SESSION['ok'] = true; $_SESSION['ip'] = $ip; unset($tent[$ip]);
        gravar("$DADOS/tentativas.json", json_encode($tent));
        header('Location: ./'); exit;
    } else {
        usleep(800000);
        $t['n']++; if ($t['n'] >= MAX_TENTATIVAS) { $t = ['n' => 0, 'ate' => time() + BLOQUEIO_SEG]; }
        $tent[$ip] = $t; gravar("$DADOS/tentativas.json", json_encode($tent));
        $erro = 'Senha incorreta.';
    }
}

if ($logado && ($_POST['acao'] ?? '') === 'sair' && csrf_ok()) {
    $_SESSION = []; session_destroy(); header('Location: ./'); exit;
}

// ---------------------------------------------------------------- salvar scripts
$scripts = ler_json("$DADOS/scripts.json", ['head' => '', 'body_topo' => '', 'body_fim' => '']);
if ($logado && ($_POST['acao'] ?? '') === 'salvar') {
    if (!csrf_ok()) { $erro = 'Sessão expirada. Recarregue a página.'; }
    else {
        $novos = [];
        foreach (SLOTS as $k => $_) {
            $v = str_replace("\r\n", "\n", (string)($_POST[$k] ?? ''));
            if (mb_strlen($v) > MAX_TAM) { $erro = 'Um dos campos passou do limite de ' . MAX_TAM . ' caracteres.'; break; }
            if (preg_match('/<!--\s*TRAFEGO-/i', $v)) { $erro = 'Os scripts não podem conter os marcadores TRAFEGO-.'; break; }
            $novos[$k] = $v;
        }
        if (!$erro) {
            $atualizadas = 0; $falhas = [];
            @mkdir("$DADOS/backups", 0750, true);
            foreach ($PAGINAS as $pg) {
                if (!is_file($pg)) { continue; }
                if (!is_writable($pg)) { $falhas[] = basename($pg) . ' (sem permissão de escrita)'; continue; }
                $html = (string)file_get_contents($pg);
                $orig = $html;
                foreach (SLOTS as $k => [$marca]) {
                    $r = injetar($html, $marca, $novos[$k]);
                    if ($r === null) { $falhas[] = basename($pg) . " (marcador $marca não encontrado)"; continue 2; }
                    $html = $r;
                }
                if ($html !== $orig) {
                    copy($pg, "$DADOS/backups/" . date('Ymd-His') . '-' . basename($pg));
                    if (!gravar($pg, $html)) { $falhas[] = basename($pg) . ' (erro ao gravar)'; continue; }
                }
                $atualizadas++;
            }
            // mantém só os backups mais recentes
            $bk = glob("$DADOS/backups/*") ?: []; rsort($bk);
            foreach (array_slice($bk, MANTER_BACKUPS * 2) as $velho) { @unlink($velho); }

            if ($falhas) { $erro = 'Não foi possível atualizar: ' . implode(', ', $falhas) . '.'; }
            if ($atualizadas) {
                $scripts = $novos;
                gravar("$DADOS/scripts.json", json_encode($novos, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT));
                $msg = 'Scripts salvos e aplicados no site (' . $atualizadas . ' página' . ($atualizadas > 1 ? 's' : '') . ').';
            }
        }
    }
}

// ---------------------------------------------------------------- alterar senha
if ($logado && ($_POST['acao'] ?? '') === 'senha') {
    $atual = (string)($_POST['atual'] ?? ''); $nova = (string)($_POST['nova'] ?? ''); $conf = (string)($_POST['confirma'] ?? '');
    if (!csrf_ok()) { $erro = 'Sessão expirada. Recarregue a página.'; }
    elseif (!password_verify($atual, $cfg['senha_hash'])) { $erro = 'A senha atual não confere.'; }
    elseif (mb_strlen($nova) < 10) { $erro = 'A nova senha precisa ter pelo menos 10 caracteres.'; }
    elseif ($nova !== $conf) { $erro = 'A confirmação não é igual à nova senha.'; }
    elseif (!is_writable($CONFIG)) { $erro = 'O arquivo admin/config.php está sem permissão de escrita.'; }
    else {
        $cfg['senha_hash'] = password_hash($nova, PASSWORD_DEFAULT);
        gravar($CONFIG, "<?php\n// Gerado automaticamente. Para trocar a senha use o painel (Alterar senha).\nreturn " . var_export($cfg, true) . ";\n");
        $msg = 'Senha alterada.';
    }
}

$ultima = is_file("$DADOS/scripts.json") ? date('d/m/Y H:i', (int)filemtime("$DADOS/scripts.json")) : null;
?><!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Painel de scripts · PJ Limpezas</title>
<style>
:root{--night:#030B2E;--deep:#0A1F75;--brand:#001BA0;--aqua:#70FFED;--ink:#0A1240;--muted:#5B6790;--line:#E2E8F8;--paper:#F5F8FF;--ok:#0E7C5A;--err:#B42318}
*{box-sizing:border-box}
body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:var(--paper)}
header{background:linear-gradient(120deg,var(--night),var(--deep));color:#fff;padding:18px 24px;display:flex;align-items:center;justify-content:space-between;gap:16px}
header b{font-size:1.05rem}header span{color:#C3CEF2;font-size:.875rem;display:block}
main{max-width:880px;margin:0 auto;padding:28px 20px 60px}
.card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:24px;margin-bottom:20px;box-shadow:0 18px 40px -30px rgba(0,27,160,.35)}
h1{font-size:1.5rem;margin:0 0 6px;letter-spacing:-.02em}h2{font-size:1.1rem;margin:0 0 4px}
p.sub{color:var(--muted);margin:0 0 18px}
label{display:block;font-weight:700;margin:18px 0 4px}
small{display:block;color:var(--muted);margin-bottom:8px;font-size:.85rem}
textarea,input[type=password]{width:100%;border:1px solid #CBD5F3;border-radius:12px;padding:12px 14px;font:14px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:#FBFCFF;color:var(--ink)}
input[type=password]{font-family:inherit;font-size:16px;min-height:48px}
textarea{min-height:150px;resize:vertical}
textarea:focus,input:focus{outline:3px solid rgba(10,45,204,.25);border-color:var(--brand)}
button{appearance:none;border:0;border-radius:999px;min-height:48px;padding:0 24px;font-weight:700;font-size:1rem;cursor:pointer;background:var(--brand);color:#fff}
button:hover{background:#0A2DCC}
button.ghost{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.35);min-height:40px;padding:0 16px;font-size:.9rem}
.row{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:20px}
.alert{padding:14px 16px;border-radius:12px;margin-bottom:20px;font-weight:600}
.alert.ok{background:#E7F8F1;color:var(--ok);border:1px solid #B6E9D4}.alert.err{background:#FDECEA;color:var(--err);border:1px solid #F7C7C1}
.login{max-width:420px;margin:10vh auto}
.meta{color:var(--muted);font-size:.875rem}
details summary{cursor:pointer;font-weight:700}
code{background:var(--paper);padding:2px 6px;border-radius:6px;font-size:.85em}
</style>
</head>
<body>
<?php if (!$logado): ?>
<main class="login">
  <div class="card">
    <h1>Painel de scripts</h1>
    <p class="sub">PJ Limpezas · acesso do gestor de tráfego</p>
    <?php if ($erro): ?><div class="alert err"><?= h($erro) ?></div><?php endif; ?>
    <form method="post" autocomplete="off">
      <input type="hidden" name="acao" value="entrar"><input type="hidden" name="csrf" value="<?= h(csrf()) ?>">
      <label for="senha">Senha</label>
      <input id="senha" name="senha" type="password" required autofocus autocomplete="current-password">
      <div class="row"><button type="submit">Entrar</button></div>
    </form>
  </div>
</main>
<?php else: ?>
<header>
  <div><b>Painel de scripts</b><span>PJ Limpezas · pjlimpezas.com.br</span></div>
  <form method="post"><input type="hidden" name="acao" value="sair"><input type="hidden" name="csrf" value="<?= h(csrf()) ?>"><button class="ghost" type="submit">Sair</button></form>
</header>
<main>
  <?php if ($msg): ?><div class="alert ok"><?= h($msg) ?></div><?php endif; ?>
  <?php if ($erro): ?><div class="alert err"><?= h($erro) ?></div><?php endif; ?>

  <form method="post" class="card">
    <h1>Scripts de rastreamento</h1>
    <p class="sub">O que você salvar aqui entra em todas as páginas do site. Para remover um script, apague o campo e salve.
      <?php if ($ultima): ?><br><span class="meta">Última alteração: <?= h($ultima) ?></span><?php endif; ?></p>
    <input type="hidden" name="acao" value="salvar"><input type="hidden" name="csrf" value="<?= h(csrf()) ?>">
    <?php foreach (SLOTS as $k => [$marca, $titulo, $ajuda]): ?>
      <label for="<?= $k ?>"><?= $titulo ?></label>
      <small><?= $ajuda ?></small>
      <textarea id="<?= $k ?>" name="<?= $k ?>" spellcheck="false" placeholder="&lt;script&gt;...&lt;/script&gt;"><?= h($scripts[$k] ?? '') ?></textarea>
    <?php endforeach; ?>
    <div class="row"><button type="submit">Salvar e aplicar no site</button><span class="meta">Um backup das páginas é guardado a cada alteração.</span></div>
  </form>

  <div class="card">
    <details>
      <summary>Como usar com o Google Tag Manager</summary>
      <p>1. No GTM, abra <b>Administrador → Instalar o Gerenciador de tags</b>.<br>
         2. Cole o primeiro código no campo <b>Scripts no &lt;head&gt;</b>.<br>
         3. Cole o segundo código (o que começa com <code>&lt;noscript&gt;</code>) no campo <b>Logo após a abertura do &lt;body&gt;</b>.<br>
         4. Salve. O site já envia para o dataLayer os eventos <code>whatsapp_click</code>, <code>phone_click</code> e <code>form_submit</code>, prontos para virar gatilhos no GTM.</p>
    </details>
  </div>

  <form method="post" class="card" autocomplete="off">
    <h2>Alterar senha</h2>
    <p class="sub">Mínimo de 10 caracteres.</p>
    <input type="hidden" name="acao" value="senha"><input type="hidden" name="csrf" value="<?= h(csrf()) ?>">
    <label for="atual">Senha atual</label><input id="atual" name="atual" type="password" required autocomplete="current-password">
    <label for="nova">Nova senha</label><input id="nova" name="nova" type="password" required minlength="10" autocomplete="new-password">
    <label for="confirma">Confirmar nova senha</label><input id="confirma" name="confirma" type="password" required minlength="10" autocomplete="new-password">
    <div class="row"><button type="submit">Alterar senha</button></div>
  </form>
</main>
<?php endif; ?>
</body>
</html>
