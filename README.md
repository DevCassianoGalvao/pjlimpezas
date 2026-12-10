# PJ Limpezas — landing page

Landing page de página única da **PJ Limpezas (PJ Soluções em Limpeza Pós Obra)**, publicada em https://www.pjlimpezas.com.br/.

## Publicar
A raiz deste repositório é o site pronto: suba tudo (exceto `_fonte/`, `README.md` e `.git`) para a raiz do domínio em um servidor Apache.
O `.htaccess` força HTTPS + www, define a página 404 e bloqueia o acesso público a `_fonte/`.

## Editar
Textos, serviços, FAQ e dados da empresa ficam em `_fonte/build.py`; estilos e scripts em `_fonte/site/assets/`.

```bash
cd _fonte
npm install
python3 build.py dist      # gera _fonte/dist/
cp -a dist/. ..            # copia o resultado para a raiz do repositório
```

## Pendências
- Fotos reais de antes/depois do Instagram @posobrajaragua (espaços marcados com `data-foto`).
- Link oficial do Perfil da Empresa no Google (`CO["google"]` e `sameAs`).
- ID do Google Tag Manager (snippet comentado no `<head>`).
- E-mail comercial, se existir.
