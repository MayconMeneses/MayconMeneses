# Ativar as estatísticas do perfil

O gerador já cria os SVGs. Para preencher os números e o calendário com dados reais, o workflow precisa consultar a API do GitHub.

1. Crie um Personal Access Token para uso somente neste workflow. Ele precisa permitir consultar as contribuições privadas (read:user) e ler os repositórios privados que você deseja incluir na composição de linguagens.
2. No repositório MayconMeneses/MayconMeneses, abra **Settings → Secrets and variables → Actions**.
3. Clique em **New repository secret**.
4. Use o nome METRICS_TOKEN e cole o token no campo de valor.
5. Abra **Actions → Atualizar perfil → Run workflow** para executar a atualização sem esperar o próximo agendamento.

Prefira o menor acesso possível e defina uma validade para o token. O escopo clássico repo é amplo: permite acesso a todos os repositórios privados da conta, não apenas leitura. Não publique o token, não o coloque no código e não o envie em conversas.

A documentação do GitHub informa que a consulta contributionsCollection só inclui contribuições de repositórios privados e internos quando a autorização inclui read:user. O token também precisa ter acesso aos repositórios privados para que suas linguagens entrem no gráfico.
