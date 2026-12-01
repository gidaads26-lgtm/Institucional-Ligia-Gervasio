# Site institucional: Lígia Gervásio, Hipnoterapeuta Clínica

Site de uma página, em um único arquivo, para a Lígia Gervásio (São José do Rio Pardo/SP e online).

## O que tem aqui

| Arquivo | Para que serve |
|---|---|
| `index.html` | O site pronto. CSS, JavaScript e fotos ficam dentro dele. Publique este arquivo. |
| `og-image.jpg` | Imagem que aparece quando o link é compartilhado no WhatsApp e nas redes (1200×630). |
| `apple-touch-icon.png`, `favicon-32.png` | Ícones do site. |
| `fonte/template.html` | O modelo do site, com os textos e o visual. |
| `fonte/build.py` | Os dados da profissional e o gerador do `index.html`. |
| `fonte/gerar_imagens.py` | Gera a `og-image.jpg` e os ícones. |
| `fonte/fotos/` | Fotos usadas no site. |

Publique na raiz do domínio estes 4 arquivos: `index.html`, `og-image.jpg`, `apple-touch-icon.png` e `favicon-32.png`.

## Como atualizar

Precisa de Python 3 com a biblioteca Pillow (`pip install pillow`).

1. Abra `fonte/build.py` e edite o bloco **DADOS DA PROFISSIONAL**:
   - `DOMINIO`: o endereço final do site, por exemplo `https://www.ligiagervasio.com.br`. Enquanto estiver vazio, o link de compartilhamento não mostra a imagem de prévia no WhatsApp.
   - `RUA`, `BAIRRO`, `CEP`: endereço do consultório. Enquanto `RUA` estiver vazia, o site diz que o endereço é informado no agendamento. Quando a rua for preenchida, aparece também o botão "Abrir no Google Maps".
   - `FOTOS_CONSULTORIO`: lista de fotos do consultório (arquivo em `fonte/fotos/` e uma descrição curta). Com fotos, aparece uma galeria: mosaico no computador, carrossel no celular e visualizador em tela cheia. A primeira foto fica em destaque.
   - `FORMACAO`: cursos que aparecem como etiquetas em Quem sou eu. Lista vazia esconde o bloco.
   - `RELATOS`: casos contados pela Lígia, sem identificar ninguém. Lista vazia esconde a seção.
   - `DEPOIMENTOS`: até 3, reais e autorizados. Lista vazia esconde a seção.
   - `WHATSAPP` e `INSTAGRAM_URL`, se mudarem.
2. Para trocar as fotos, substitua `fonte/fotos/hero.jpg` (quadrada) e `fonte/fotos/quem-sou-eu.jpg` (vertical, 4:5) mantendo os nomes.
3. Rode na pasta do projeto:

   ```
   python3 fonte/build.py
   python3 fonte/gerar_imagens.py   # só se mudar a foto da Hero ou os dados da imagem de compartilhamento
   ```

4. Depois de trocar a `og-image.jpg` num site já publicado, aumente o `?v=1` para `?v=2` no `build.py` (procure por `og-image.jpg?v=1`) e gere de novo, para o WhatsApp buscar a imagem nova.

Os textos das seções ficam em `fonte/template.html`. Edite lá e rode o `build.py` de novo.

## Identidade visual

- Fontes: Gloock (títulos) e Onest (texto), do Google Fonts.
- Cores (tiradas da fachada verde, das paredes azuis e da madeira do consultório): névoa #EEF0ED (fundo), sálvia #4A6656 (botões e destaques), ardósia #22303C (títulos e painéis), dourado #C9A46A (anéis e acentos), névoa azul #A9B9C6 (camada dos títulos), texto #3A4046.
- Assinatura: títulos em duas camadas (uma cópia deslocada que se junta ao texto) e anéis concêntricos dourados.
