# PJ Limpezas — landing page

Landing page de página única da **PJ Limpezas (PJ Soluções em Limpeza Pós Obra)**, publicada em https://www.pjlimpezas.com.br/.

## Publicar
A raiz deste repositório é o site pronto: suba tudo (exceto `_fonte/`, `README.md` e `.git`) para a raiz do domínio em um servidor Apache.
O `.htaccess` força HTTPS + www, define a página 404 e bloqueia o acesso público a `_fonte/`.

## Painel de scripts (gestor de tráfego)
Em `/admin/` (PHP 8+). O gestor cola os códigos (GTM, GA4, Meta Pixel…) e o painel grava direto no `index.html` e no `404.html`, entre os marcadores `TRAFEGO-*`.
- O servidor precisa dar permissão de escrita ao PHP em `index.html`, `404.html`, `admin/config.php` e `admin/data/`.
- `admin/config.php` (hash da senha) não fica no Git: ele vai no zip de entrega. A senha é trocada pelo próprio painel.
- O painel não funciona na Vercel (lá não roda PHP); use o servidor Apache/PHP.
- Ao gerar o site de novo com o `build.py`, abra o painel e clique em **Salvar** para reaplicar os scripts.

## Editar
Textos, serviços, FAQ e dados da empresa ficam em `_fonte/build.py`; estilos e scripts em `_fonte/site/assets/`.

```bash
cd _fonte
npm install
python3 build.py dist      # gera _fonte/dist/
cp -a dist/. ..            # copia o resultado para a raiz do repositório
```

## Pendências
- Validação final das descrições dos 9 serviços pela cliente.
- ID do Google Tag Manager: o gestor insere pelo painel `/admin/`.
