# -*- coding: utf-8 -*-
"""Episódios da GERAÇÃO NOVA (18/10/2026): formatos CONVERSA e COMO FUNCIONA, renderizados por
`python -m animado.render <id>` (workflow `render-animado.yml`).

Por que um módulo próprio: o portão de aprovação (`checar_aprovacoes.py`) importa todo
`episodios*.py` e confere o hash canônico de cada dict contra `aprovacoes.json`. Mudar uma
vírgula de um episódio já aprovado reprova o portão até nova aprovação — de propósito.

Regras de conteúdo (iguais às do resto do motor): todo fato vem do acervo já aprovado (episódios
anteriores, sequências e carrosséis publicados); CFM 2.336 (sem promessa, sem sensacionalismo,
humor da situação e nunca do paciente, nenhuma complicação vira piada, alongamento NUNCA sob
ângulo de altura/estética); sinal de alarme sempre com a conduta do acervo, nunca o direct.

Campos:
  CONVERSA:      id, formato="conversa", serie, familia, icone, personagem, gancho[2], falas[{quem, texto}],
                 cta, legenda
  COMO FUNCIONA: id, formato="como_funciona", serie, familia, cena (módulo em animado/), gancho[2],
                 roteiro[frases], cta (= última frase do roteiro), legenda,
                 tela[rótulos] = TODO texto que a cena desenha além da legenda karaokê e da identificação
  opcional:      cta_legenda — a CTA da LEGENDA quando a do vídeo usa pronome do personagem ("a gente",
                 "um de nós"): na legenda, assinada pelo médico, o pronome mudaria de dono.
`familia` escolhe a menção da legenda (reconstrucao | pediatria).

`tela` (auditoria 19/10): rótulos como "RAIO-X CONFIRMA" ou um contador "DIA 40" ficavam só no
código da cena, fora do hash de aprovação e do portão CFM. Agora o render anota todo texto
desenhado e RECUSA o vídeo se algo não estiver no episódio; a lista vai para o arquivo-irmão
reels/_preview_<id>.json, que o checar_entretenimento audita.
"""

EPISODIOS_ENTRETENIMENTO = [
    # ------------------------------------------------------------ pilotos aprovados em 18/10/2026
    {
        "id": "cf_alongamento",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_alongamento",
        "gancho": ["CORTAR O OSSO", "DE PROPÓSITO?"],
        # fases: on_tres_fases (latência "alguns dias", distração "o milímetro por dia", consolidação
        # "costuma ser a fase mais longa"); "Z" = o osso dormindo na pausa ("pro osso acordar")
        "tela": ["PELE", "NERVO", "VASO", "DE PROPÓSITO", "Z", "FASE 1", "PAUSA", "alguns dias",
                 "FASE 2", "1 MM", "por dia", "FASE 3", "CONSOLIDAÇÃO", "a fase mais longa"],
        "roteiro": [
            "Pra alongar uma perna mais curta, o primeiro passo é cortar o osso. De propósito.",
            "Um aparelho por fora, o fixador, segura as duas partes.",
            "Alguns dias parado, pro osso acordar. Aí começa a separar: cerca de um milímetro por dia.",
            "E o corpo preenche o espaço com osso novo.",
            "Pele, nervo e vaso esticam junto. Por isso é devagar, de propósito.",
            "Depois, o osso novo endurece. E o aparelho sai.",
            "Manda pra quem não sabia que isso era possível.",
        ],
        "cta": "Manda pra quem não sabia que isso era possível.",
        "legenda": (
            "Pra alongar uma perna mais curta que a outra (discrepância de membro), o primeiro passo é "
            "cortar o osso — de propósito. Depois de alguns dias parado, o fixador externo começa a separar "
            "as partes, cerca de um milímetro por dia, em pequenos ajustes, e o corpo preenche o espaço com "
            "osso novo. Pele, nervo e vaso esticam junto com o osso, e são eles que ditam o limite seguro: por "
            "isso o alongamento ósseo é devagar. Depois vem a consolidação, quando o osso novo endurece o "
            "suficiente para aguentar carga, e o aparelho sai."
        ),
    },
    {
        "id": "cv_fixador",
        "formato": "conversa",
        "serie": "Se pudesse responder",
        "familia": "reconstrucao",
        "icone": "fixador",
        "personagem": "seu fixador",
        "gancho": ["SE O SEU FIXADOR", "PUDESSE RESPONDER…"],
        "falas": [
            {"quem": "P", "texto": "Você engancha em toda calça."},
            {"quem": "F", "texto": "Eu sei. Calça com zíper do lado veste sem esbarrar em mim."},
            {"quem": "P", "texto": "E de noite? Não acho posição."},
            {"quem": "F", "texto": "Travesseiro de apoio embaixo da perna. Ele me protege, e protege a outra perna."},
            {"quem": "P", "texto": "Todo mundo fica olhando."},
            {"quem": "F", "texto": "Deixa olhar. Enquanto isso, eu seguro o seu osso, e ele vai se refazendo."},
            {"quem": "P", "texto": "Quando você vai embora?"},
            {"quem": "F", "texto": "Quem decide quando eu saio é o raio-X. Até lá, limpa meus pinos todo dia, combinado?"},
        ],
        "cta": "Manda pra quem tá convivendo com um de nós.",
        "cta_destaque": ["manda", "nós"],
        "legenda": (
            "Conviver com o fixador externo tem truques: calça com zíper lateral veste sem esbarrar no "
            "aparelho, e um travesseiro de apoio embaixo da perna protege o fixador e a outra perna durante o "
            "sono. A higiene diária dos trajetos dos pinos faz parte da rotina. E quem define quando o fixador "
            "sai é o raio-X, que confirma a fase da consolidação do osso."
        ),
    },
    # ------------------------------------------------------------ lote 1 — 19/10/2026
    # Escrito por roteirista + verificado por refutador adversarial (workflow lote-entretenimento-1):
    # cada fala com fato tem trecho LITERAL do acervo aprovado. cv_gesso_filho: para dedos roxos/frios
    # o acervo tem 3 condutas (PS na hora / retorno imediato / contato no mesmo dia); ficou a MAIS
    # urgente (gesso_pos_op_kids), para não minimizar sinal de alarme. cf_fratura_cola: SEM raio-X
    # simulado (guardrail de exame) e sem formato de calo que o acervo não descreve.
    {
        "id": "cv_gesso_filho",
        "formato": "conversa",
        "serie": "Se pudesse responder",
        "familia": "pediatria",
        "icone": "gesso",
        "personagem": "o gesso do seu filho",
        "gancho": ["SE O GESSO DO SEU", "FILHO RESPONDESSE…"],
        "falas": [
            {"quem": "P", "texto": "Ele quer enfiar a régua em você pra coçar."},
            {"quem": "F", "texto": "Régua não! Arranhão aqui dentro pode infeccionar. Coçou? Ar frio de secador, nunca quente."},
            {"quem": "P", "texto": "Dar banho com você virou uma novela."},
            {"quem": "F", "texto": "Pra mim também. Capa impermeável e nunca me mergulha: molhado, eu perco a função e machuco a pele."},
            {"quem": "P", "texto": "Ele quer guardar carrinho dentro de você."},
            {"quem": "F", "texto": "Não sou garagem! Cobre a minha abertura: brinquedo, areia e migalha não podem cair aqui."},
            {"quem": "P", "texto": "Os dedinhos dele ficaram frios e roxos."},
            {"quem": "F", "texto": "Isso não espera: pronto-socorro na hora, avisando a equipe. Posso estar apertando a circulação."},
        ],
        "cta": "Manda pra quem tem criança engessada em casa.",
        "cta_destaque": ["manda", "engessada"],
        "legenda": (
            "Na ortopedia pediátrica, o gesso protege, mas a rotina da casa muda. Coceira se alivia com "
            "ar frio de secador (nunca quente e nunca com objeto lá dentro), o banho é com capa "
            "impermeável, sem mergulhar o gesso, e a abertura fica coberta para brinquedo, areia ou "
            "migalha não caírem. Dedos roxos, pálidos ou frios, formigamento, inchaço forte, dor que "
            "cresce apesar do remédio, ou a criança muito agitada e chorando sem parar: isso não espera. "
            "Pronto-socorro na hora, avisando a equipe no caminho."
        ),
    },
    {
        "id": "cv_osso",
        "formato": "conversa",
        "serie": "Se pudesse responder",
        "familia": "reconstrucao",
        "icone": "osso",
        "personagem": "seu osso",
        "gancho": ["SE O SEU OSSO", "PUDESSE RESPONDER…"],
        "falas": [
            {"quem": "P", "texto": "Já faz semanas. Por que você não cola logo?"},
            {"quem": "F", "texto": "Calma, cada osso tem seu ritmo. Faço um calo no lugar da fratura, e ele vai ganhando resistência."},
            {"quem": "P", "texto": "E um cigarrinho, atrapalha?"},
            {"quem": "F", "texto": "Pra você, um cigarrinho. Pra mim, vaso apertado e menos sangue e oxigênio. Parar faz diferença."},
            {"quem": "P", "texto": "Como eu sei que você tá colando?"},
            {"quem": "F", "texto": "Pergunta pro raio-X: ele é meu boletim. A cada controle, mostra minha evolução. Não pula nenhum."},
            {"quem": "P", "texto": "Tô me sentindo ótimo. Já posso pisar?"},
            {"quem": "F", "texto": "Pisar conforme a equipe liberar me estimula. O quanto pisar, quem define é o plano, não a coragem."},
        ],
        "cta": "Manda pra quem tá esperando o osso colar.",
        "cta_destaque": ["manda", "colar"],
        "legenda": (
            "Cada osso tem seu ritmo: o tempo de consolidação varia de semanas a meses, sem prazo único. "
            "Na cicatrização, o corpo forma um calo, tecido novo no lugar da fratura, que vai ganhando "
            "resistência com o tempo. O cigarro atrapalha porque a nicotina aperta os vasos e reduz o "
            "sangue e o oxigênio que chegam ao osso; parar durante a recuperação faz diferença. Pisar "
            "conforme a equipe liberar estimula a consolidação, e quem define o quanto pisar é o plano "
            "de tratamento. Quem mostra a evolução são as radiografias seriadas, por isso não pule os "
            "raio-X de controle."
        ),
    },
    {
        "id": "cv_muleta",
        "formato": "conversa",
        "serie": "Se pudesse responder",
        "familia": "reconstrucao",
        "icone": "muleta",
        "personagem": "sua muleta",
        "gancho": ["SE A SUA MULETA", "PUDESSE RESPONDER…"],
        "falas": [
            {"quem": "P", "texto": "Minha axila tá me odiando."},
            {"quem": "F", "texto": "Ela tem razão: o peso vai nas mãos, não nela. Apoiar ali comprime nervo e o braço pode formigar."},
            {"quem": "P", "texto": "Te regulei no olhômetro. Tá bom?"},
            {"quem": "F", "texto": "Tira a prova: em pé, meu topo fica 2 a 3 dedos abaixo da axila, com o cotovelo levemente dobrado."},
            {"quem": "P", "texto": "A escada lá de casa tá me encarando."},
            {"quem": "F", "texto": "Subindo: perna boa primeiro. Descendo: eu e a perna em tratamento primeiro. Corrimão, se tiver."},
            {"quem": "P", "texto": "Hoje bateu coragem. Posso pisar com tudo?"},
            {"quem": "F", "texto": "Adoro a coragem, mas quem decide o quanto você pisa é a sua equipe, não ela. Até lá, conta comigo."},
        ],
        "cta": "Manda pra quem tá de muleta ou cuida de quem tá.",
        "cta_destaque": ["manda", "muleta"],
        "legenda": (
            "Muleta mal ajustada atrapalha. O peso vai nas mãos, não na axila: o apoio axilar comprime "
            "nervos e pode causar formigamento e fraqueza no braço. Em pé, o topo da muleta fica 2 a 3 "
            "dedos abaixo da axila, com o cotovelo levemente dobrado no apoio das mãos. Na escada, a "
            "perna boa sobe primeiro; na descida, vão primeiro as muletas e a perna em tratamento, com "
            "corrimão sempre que existir. E, no pós-operatório ou na reconstrução óssea com fixador "
            "externo, o quanto pisar não é data fixa nem questão de coragem: a liberação de carga é "
            "individual, e quem define é o plano de tratamento, no ritmo da sua equipe."
        ),
    },
    {
        "id": "cv_pinos",
        "formato": "conversa",
        "serie": "Se pudesse responder",
        "familia": "reconstrucao",
        "icone": "pinos",
        "personagem": "seus pinos",
        "gancho": ["SE OS SEUS PINOS", "PUDESSEM RESPONDER…"],
        "falas": [
            {"quem": "P", "texto": "Limpar vocês todo santo dia?"},
            {"quem": "F", "texto": "Todo dia. Mãos lavadas e uma gaze pra cada um: a gente é vizinho, mas não divide gaze."},
            {"quem": "P", "texto": "Um de vocês tá meio vermelhinho."},
            {"quem": "F", "texto": "Calma: reação leve na pele em volta da gente é comum. O que importa é se piora em vez de melhorar."},
            {"quem": "P", "texto": "E se piorar, espero a consulta?"},
            {"quem": "F", "texto": "Não. Pus, mau cheiro, vermelhidão que cresce, dor nova: avisa a equipe cedo. Febre: pronto-socorro."},
            {"quem": "P", "texto": "E se um de vocês parecer frouxo?"},
            {"quem": "F", "texto": "Dá vontade de apertar, a gente sabe. Não aperta por conta própria: avisa logo a equipe."},
        ],
        "cta": "Manda pra quem limpa a gente todo dia.",
        "cta_destaque": ["manda", "gente"],
        "legenda": (
            "Os pinos do fixador externo pedem higiene diária dos trajetos, do jeito que a sua equipe "
            "ensinou: mãos lavadas e um material para cada pino, nunca a mesma gaze de um pino para o "
            "outro. Reação leve na pele ao redor do pino é comum; o que muda a leitura é a evolução. "
            "Secreção com pus ou mau cheiro, vermelhidão que aumenta ou dor nova pedem contato precoce "
            "com a equipe; com febre, pronto-socorro. Pino que parece frouxo: comunique logo a equipe e "
            "não aperte por conta própria."
        ),
    },
    {
        "id": "cf_fratura_cola",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_fratura_cola",
        "gancho": ["QUEM COLA UM", "OSSO QUEBRADO?"],
        "tela": ["COÁGULO", "INFLAMAÇÃO", "ETAPA 1", "EM OBRAS", "CALO ÓSSEO", "OSSO ESTÁVEL", "SANGUE CHEGANDO",
                 "SEM INFECÇÃO", "RESISTÊNCIA", "OSSO MADURO", "1 COÁGULO", "2 CALO", "3 OSSO MADURO",
                 "SEMANAS A MESES", "sem prazo único", "RAIO-X", "RAIO-X CONFIRMA"],
        "roteiro": [
            "Quem cola um osso quebrado? O próprio corpo.",
            "Primeiro, coágulo e inflamação. Faz parte: é a primeira etapa.",
            "Depois, começa a obra: o corpo forma tecido novo, o calo ósseo, uma ponte entre as pontas.",
            "Pra ponte firmar, precisa de osso estável, sangue chegando e nenhuma infecção.",
            "Com o tempo, o calo ganha resistência e vira osso maduro.",
            "Leva semanas a meses. Quem confirma o fim da obra é o raio-X.",
            "Manda pra quem tá esperando o osso colar.",
        ],
        "cta": "Manda pra quem tá esperando o osso colar.",
        "legenda": (
            "Quem cola um osso quebrado é o próprio corpo. A consolidação (o osso colar) vai do coágulo "
            "e da inflamação, que é a primeira etapa, ao calo ósseo, o tecido novo que o corpo forma no "
            "lugar da fratura, e daí ao osso maduro. Para firmar, precisa de um tripé: estabilidade, "
            "sangue chegando e nenhuma infecção. Quando um desses falha, a consolidação emperra. A "
            "estabilidade é o motivo de existirem placas, hastes e fixadores: segurar o osso enquanto "
            "ele cicatriza. Com o tempo, o calo vai ganhando resistência. Leva de semanas a meses, sem "
            "prazo único, e é o raio-X que acompanha e confirma: não pule as consultas de raio-X de "
            "controle.\n\nDor intensa nova, febre, inchaço súbito ou membro que parece estar em ângulo "
            "diferente: pronto-socorro e avise a equipe. Não espere a consulta."
        ),
    },
    # ------------------------------------------------------------ lote 2 — 19/10/2026
    # "temas levemente repetidos, priorizando aqueles que tiveram mais sucesso" (Rafael, 19/10): os
    # temas vêm do ranking refutado (correção de época). Escrito por roteirista + refutado por
    # verificador adversarial (workflow lote-entretenimento-2): cada fala com fato tem trecho LITERAL
    # do acervo aprovado. cv_dor_crescimento: a conduta mais urgente do acervo (febre + manqueira =
    # atendimento no mesmo dia, pnc_mancar_febre) fica para a combinação que a pede.
    {
        "id": "cv_pe_chato",
        "formato": "conversa",
        "serie": "Se pudesse responder",
        "familia": "pediatria",
        "icone": "tenis",
        "personagem": "o tênis do seu filho",
        "gancho": ["SE O TÊNIS DO SEU", "FILHO RESPONDESSE…"],
        "falas": [
            {"quem": "P", "texto": "Paguei caro pra você corrigir o pé chato."},
            {"quem": "F", "texto": "Essa ideia vende muito, mas não corrijo pé: eu protejo. Flexível, leve e no tamanho certo já basta."},
            {"quem": "P", "texto": "E a palmilha que a loja ofereceu?"},
            {"quem": "F", "texto": "Mora aqui dentro e também não esculpe arco. Pé chato flexível e sem dor costuma melhorar crescendo."},
            {"quem": "P", "texto": "Então o que ajuda de verdade?"},
            {"quem": "F", "texto": "Me tirar em casa! É minha folga: tempo descalço, num chão seguro, estimula o pé de verdade."},
            {"quem": "P", "texto": "E quando eu devo me preocupar?"},
            {"quem": "F", "texto": "Se o pé dói, é durinho e travado, ou só um lado é chato: aí vale passar com o ortopedista."},
        ],
        "cta": "Manda pra quem ia gastar achando que corrige.",
        "cta_destaque": ["manda", "corrige"],
        "legenda": (
            "Tênis caro não molda nem corrige o pé da criança: o arco e a musculatura se desenvolvem com o "
            "movimento, andando, correndo, sentindo o chão, e o papel do calçado é proteger: flexível, leve "
            "e no tamanho certo já basta. A palmilha também não molda o arco, e o pé chato (pé plano) "
            "flexível e indolor, na maioria das vezes, melhora com o crescimento, sem tratamento. O que de "
            "fato ajuda não custa nada: tempo descalço em casa, em piso seguro, estimula o pé de verdade. O "
            "que merece avaliação é o pé que dói, que é rígido ou que ficou chato só de um lado."
        ),
    },
    {
        "id": "cv_dor_crescimento",
        "formato": "conversa",
        "serie": "Se pudesse responder",
        "familia": "pediatria",
        "icone": "pernas",
        "personagem": "as pernas do seu filho",
        "gancho": ["SE AS PERNAS DO SEU", "FILHO RESPONDESSEM…"],
        "falas": [
            {"quem": "P", "texto": "Ontem à noite ele chorou de dor nas pernas."},
            {"quem": "F", "texto": "Nas duas, né? No fim do dia ou de noite, sem inchar e sem febre: esse é o nosso jeitão clássico."},
            {"quem": "P", "texto": "E hoje cedo já saiu correndo pela casa."},
            {"quem": "F", "texto": "De noite a gente reclama; de dia, quer pular. É justamente esse contraste que tranquiliza."},
            {"quem": "P", "texto": "Dor de crescimento existe ou é desculpa?"},
            {"quem": "F", "texto": "Existe, e é comum na infância. Não é frescura: nem nossa, nem dele."},
            {"quem": "P", "texto": "E quando não é do crescimento?"},
            {"quem": "F", "texto": "Dor num ponto só, inchaço, manqueira ou febre: não espera, avalia. Mancou com febre? No mesmo dia."},
        ],
        "cta": "Manda pra quem já perdeu o sono com essa dor.",
        "cta_destaque": ["manda", "sono"],
        "legenda": (
            "Dor de crescimento existe, é comum na infância e não é frescura. O padrão que tranquiliza: dói "
            "nas duas pernas, no fim do dia ou à noite, sem inchaço e sem febre, e some pela manhã, com a "
            "criança brincando normal no dia seguinte. Fogem desse padrão e merecem avaliação na ortopedia "
            "pediátrica: dor sempre no mesmo ponto; inchaço, calor ou febre junto; e dor que invade o dia, "
            "fazendo mancar, limitar o brincar ou acordar sempre. Com febre e manqueira juntas, procure "
            "atendimento no mesmo dia."
        ),
    },
    {
        "id": "cv_perna_curta",
        "formato": "conversa",
        "serie": "Se pudesse responder",
        "familia": "reconstrucao",
        "icone": "fita",
        "personagem": "a fita métrica",
        "gancho": ["SE A FITA MÉTRICA", "PUDESSE RESPONDER…"],
        "falas": [
            {"quem": "P", "texto": "Vou medir essa perna mais curta com você."},
            {"quem": "F", "texto": "Comigo? Sou de costura, não de osso! Osso se mede no milímetro: exame de imagem, a escanometria."},
            {"quem": "P", "texto": "Deu diferença. Vai ter que operar?"},
            {"quem": "F", "texto": "Nem sempre. Pequena costuma pedir palmilha e observação. Maior pode ter indicação de correção."},
            {"quem": "P", "texto": "E se for criança, que ainda tá crescendo?"},
            {"quem": "F", "texto": "Aí nem uma medida só basta, imagina eu. Mede e remede, prevendo a diferença no fim do crescimento."},
            {"quem": "P", "texto": "E quando eu me preocupo?"},
            {"quem": "F", "texto": "Mancar novo ou piorando, dor no quadril ou na coluna, diferença crescendo rápido: procure avaliação."},
        ],
        "cta": "Manda pra quem convive com essa diferença.",
        "cta_destaque": ["manda", "diferença"],
        "legenda": (
            "Uma perna mais curta que a outra (discrepância de membro) se mede com exame de imagem, não no "
            "olho nem na fita métrica: a escanometria mostra no milímetro o comprimento real de cada osso. E "
            "nem sempre precisa operar: diferenças pequenas costumam ser conduzidas com palmilha de "
            "compensação e observação, e as maiores podem ter indicação de correção, conforme a magnitude, a "
            "idade e a causa. Na criança, que ainda cresce, mede-se e remede-se ao longo do tempo, prevendo "
            "a diferença no final do crescimento. Mancar que apareceu ou piorou, dor no quadril ou na "
            "coluna, ou diferença que aumenta rápido na criança: procure avaliação."
        ),
    },
    # cf_transporte_osseo: caso da literatura tratado por OUTRA equipe (Pentela et al., J Orthop Case Rep
    # 2023) — atribuição na tela o vídeo inteiro, "ilustração esquemática", desfecho honesto (1,5 cm de
    # encurtamento e rigidez no tornozelo) e a fonte na legenda. cf_osteomielite: tom sóbrio, bactéria não
    # vira personagem; conduta pós-cirurgia = infeccao_ferida_curto (aprovado 30/07). Cenas construídas,
    # revisadas por revisor adversarial e corrigidas (workflow cenas-lote2-como-funciona, 19/10).
    {
        "id": "cf_transporte_osseo",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_transporte_osseo",
        "gancho": ["FALTAVAM 17 CM", "DE OSSO. E AGORA?"],
        "tela": [
            "Caso real da literatura",
            "tratado por outra equipe",
            "ilustração esquemática",
            "17 cm",
            "osso da canela (tíbia)",
            "fixador de Ilizarov",
            "corte no osso saudável",
            "DE PROPÓSITO",
            "UM PEDAÇO VIAJA",
            "osso novo",
            "atrás do segmento",
            "4 MESES",
            "aos poucos",
            "TRANSPORTE ÓSSEO",
            "mesmo princípio do alongamento ósseo",
            "OSSO",
            "COMPRIMENTO",
            "FUNÇÃO",
            "neste caso: ficou 1,5 cm",
            "de encurtamento e rigidez",
            "no tornozelo",
            "cada caso é único",
            "Caso publicado, tratado por outra equipe",
        ],
        "roteiro": [
            "Caso real: ele perdeu dezessete centímetros do osso da canela num acidente.",
            "Com o fixador de Ilizarov segurando a perna, os médicos cortaram o osso saudável. De propósito.",
            "O pedaço cortado foi deslizando, devagarinho, pra dentro da falha.",
            "Atrás dele, no rastro, o corpo fabricava osso novo.",
            "Quatro meses assim. É o transporte ósseo, o mesmo princípio do alongamento.",
            "O objetivo é devolver osso, comprimento e função.",
            "Manda pra quem acha que falta de osso não tem solução.",
        ],
        "cta": "Manda pra quem acha que falta de osso não tem solução.",
        "legenda": (
            "Ele perdeu 17,2 cm do osso da canela (tíbia) num acidente de trânsito. Caso real publicado na "
            "literatura médica, tratado por outra equipe."
            "\n\n"
            "Com o fixador circular de Ilizarov, os médicos cortaram o osso saudável e foram puxando o "
            "segmento aos poucos, por 4 meses, para dentro da falha. Atrás dele, o corpo fabricava osso "
            "novo. É o transporte ósseo: a mesma osteogênese por distração do alongamento ósseo, usada para "
            "vencer perdas grandes de osso depois de trauma ou infecção, num tratamento longo, em etapas. O "
            "objetivo é devolver osso, comprimento e função. Reconstrução de função, nunca estética."
            "\n\n"
            "O desfecho, com a parte honesta: ele voltou ao trabalho andando sem apoio e a perna foi "
            "preservada, mas ficou com 1,5 cm de encurtamento e uma contratura de 10° no tornozelo. Cada "
            "caso é único: este é o relato de um paciente, publicado pelos médicos que o trataram. As "
            "ilustrações são esquemáticas, não são imagens do paciente."
            "\n\n"
            "Fonte: Pentela HK, Harshavardhan JKG, Suriyakumar S. Journal of Orthopaedic Case Reports, "
            "2023;13(5):9-13."
        ),
    },
    {
        "id": "cf_osteomielite",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_osteomielite",
        "gancho": ["OSSO TAMBÉM", "PEGA INFECÇÃO?"],
        "tela": [
            "OSTEOMIELITE",
            "infecção no osso",
            "PORTAS DE ENTRADA",
            "FRATURA EXPOSTA",
            "CIRURGIA",
            "SANGUE",
            "POR DENTRO",
            "DOR QUE NÃO PASSA",
            "INCHAÇO",
            "CALOR",
            "VERMELHIDÃO",
            "ÀS VEZES FEBRE",
            "OU SECREÇÃO",
            "NÃO IGNORE",
            "1 COMBATER A INFECÇÃO",
            "2 REMOVER O OSSO DOENTE",
            "3 RECONSTRUIR, SE SOBRAR VÃO",
            "OSSO DOENTE",
            "VÃO",
            "SEMPRE INDIVIDUALIZADO",
            "DEPOIS DA CIRURGIA",
            "FEBRE",
            "PUS",
            "FERIDA QUE ABRIU",
            "VERMELHIDÃO SE ALASTRANDO",
            "PRONTO-SOCORRO NA HORA",
            "AVISE A EQUIPE",
        ],
        "roteiro": [
            "Osso também pega infecção? Pega. Tem nome: osteomielite.",
            "Pode entrar por fratura exposta, cirurgia ou pelo sangue.",
            "Instalada, pode ir destruindo o osso por dentro.",
            "Dor que não passa, inchaço, calor, vermelhidão, às vezes febre ou secreção: não ignore.",
            "Tem tratamento: combater a infecção, remover o osso doente e, se sobrar um vão, reconstruir.",
            "Operou e veio febre, pus, ferida que abriu ou vermelhidão se alastrando? Pronto-socorro na hora, avisando a equipe.",
            "Manda pra quem operou há pouco.",
        ],
        "cta": "Manda pra quem operou há pouco.",
        "legenda": (
            "O osso também pega infecção: a osteomielite. Ela pode entrar por uma fratura exposta, depois de "
            "uma cirurgia, ou até viajar pelo sangue, vinda de uma infecção em outro lugar do corpo. Quando "
            "se instala, pode ir destruindo o osso por dentro. Sinais comuns: dor que não passa, inchaço, "
            "calor e vermelhidão no local, às vezes febre ou secreção. Não é pra ignorar. Tem tratamento: "
            "combater a infecção, remover o osso doente e, quando sobra um vão, reconstruir o que se perdeu "
            "com as técnicas do alongamento ósseo, sempre de forma individualizada. Sem resolver a infecção, "
            "nenhuma reconstrução se sustenta. Após infecções com perda óssea, a reconstrução é por etapas: "
            "controlar a infecção e depois recompor o osso, às vezes com transporte ósseo."
            "\n\n"
            "Depois de uma cirurgia, se houver febre, pus, ferida que abriu ou vermelhidão se alastrando "
            "pela pele: pronto-socorro na hora, avisando a equipe no caminho."
        ),
    },
    {
        "id": "cf_pe_virado",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_pe_virado",
        "gancho": ["ANDAR DE POMBINHO?", "PODE SER A COXA."],
        "tela": [
            "PRA DENTRO",
            "?",
            "PÉ",
            "CANELA",
            "COXA",
            "ROTAÇÃO NATURAL",
            "PRA FORA",
            "NA MAIORIA DAS VEZES",
            "SOZINHO",
            "SÓ DE UM LADO",
            "DOR",
            "QUEDAS DEMAIS",
            "PIORA EM VEZ",
            "DE MELHORA",
            "VALE O ORTOPEDISTA OLHAR",
        ],
        "roteiro": [
            "Andar de pombinho: o pé vira pra dentro.",
            "De onde vem? Pode ser um leve giro no pé, na canela ou até na coxa.",
            "Costuma ser a rotação natural dos ossos na infância, pra dentro ou pra fora.",
            "Com o crescimento, na maioria das vezes, o pé alinha sozinho.",
            "O alerta: só de um lado, dor, quedas demais, ou piora em vez de melhora.",
            "Aí vale o ortopedista olhar.",
            "Manda pra quem se preocupa com o andar de pombinho.",
        ],
        "cta": "Manda pra quem se preocupa com o andar de pombinho.",
        "legenda": (
            "Pé pra dentro ao andar, o famoso andar de pombinho. Pode vir de uma leve torção (um giro) do "
            "pé, da canela ou do osso da coxa, todas variações comuns do crescimento, bem conhecidas da "
            "ortopedia pediátrica. Costuma refletir a rotação natural dos ossos, que na infância faz muitos "
            "pés virarem para dentro (ou para fora). A regra é o tempo: conforme a criança cresce, a rotação "
            "costuma se ajustar sozinha, na maioria das vezes sem precisar de tratamento."
            "\n\n"
            "No bebê existe também o metatarso aduto, em que a parte da frente do pé vira para dentro: é "
            "comum, costuma ser flexível e é diferente do pé torto. O acompanhamento define a necessidade de "
            "tratamento."
            "\n\n"
            "O alerta é quando ocorre só de um lado, dói, causa quedas demais, ou piora em vez de melhorar. "
            "Aí vale o ortopedista olhar. Para a consulta, vídeos curtos do andar, de frente e de costas, "
            "ajudam: o celular mostra o que a criança nem sempre repete no consultório."
        ),
    },
    # ------------------------------------------------------------ lote 3 — 19/10/2026 (só COMO FUNCIONA)
    # "você precisa de produzir mais conteudos como o de alongamento para poder deixar essa serie de
    # responder vez ou outra somente" (Rafael, 19/10). Fatos SÓ de fonte publicada ou de lote aprovado
    # (lab/lote3/fontes.json; o lote LEGADO-PRE-GATE pendente de ratificação não vale): 152 fontes
    # conferidas literalmente. Roteirista + verificador adversarial (workflow lote-3-como-funciona) e
    # cena construída, revisada por revisor adversarial e corrigida (cenas-lote3-como-funciona).
    {
        "id": "cf_eixo_perna",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_eixo_perna",
        "gancho": ["TODA PERNA TEM", "UMA LINHA"],
        "tela": [
            "LINHA INVISÍVEL",
            "O EIXO",
            "PESO",
            "REPARTE O PESO",
            "CARGA DEMAIS",
            "UM LADO",
            "ANTES DA HORA",
            "NO ADULTO",
            "NÃO SE AJEITA SOZINHA",
            "OSTEOTOMIA",
            "OSTEO = OSSO",
            "TOMIA = CORTE",
            "CORTE PLANEJADO",
            "MEDE O EIXO",
            "ONDE",
            "QUANTO",
            "EIXO CERTO",
            "FIXA",
            "JÁ ALINHADO",
            "REORGANIZAR",
            "A CARGA",
            "FUNÇÃO, NUNCA ESTÉTICA",
        ],
        "roteiro": [
            "Toda perna tem uma linha invisível: o eixo.",
            "Perna alinhada reparte o peso no joelho.",
            "Torta, joga carga demais num lado. E pode desgastar antes da hora.",
            "No adulto, quando entorta, não se ajeita sozinha.",
            "O caminho costuma ser a osteotomia: um corte planejado no osso.",
            "Antes, mede o eixo e define onde e quanto corrigir.",
            "Corta, reposiciona no eixo certo e fixa, pra cicatrizar já alinhado. É reorganizar a carga.",
            "Manda pra quem convive com uma perna torta.",
        ],
        "cta": "Manda pra quem convive com uma perna torta.",
        "legenda": (
            "Toda perna tem um eixo, e o alinhamento das pernas distribui a carga na cartilagem. Na "
            "deformidade angular, o eixo do osso está desviado: um osso fora de eixo joga carga demais num "
            "canto da articulação, pode sobrecarregar um lado e acelerar o desgaste. No adulto, a perna "
            "torta não se ajeita sozinha e costuma vir de uma fratura que colou torta (a consolidação "
            "viciosa, quando o osso cola, mas torto), de sequelas antigas ou de desgaste. O caminho costuma "
            "ser a osteotomia (osteo = osso, tomia = corte), um corte planejado no osso: antes, mede-se o "
            "eixo e define-se o ponto da osteotomia; depois, o osso é cortado, reposicionado no eixo certo e "
            "fixado para cicatrizar alinhado, e às vezes a correção é gradual, com um aparelho. O objetivo é "
            "um membro alinhado e funcional: função, nunca estética."
            "\n\n"
            "Perna que muda de forma, ou desconforto ao apoiar que não melhora: procure avaliação."
        ),
    },
    {
        "id": "cf_fixador_circular",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_fixador_circular",
        "gancho": ["QUE GAIOLA É ESSA", "NA PERNA?"],
        "tela": [
            "FIXADOR CIRCULAR",
            "DE ILIZAROV",
            "PINOS",
            "ATÉ O OSSO",
            "ANÉIS",
            "SEGURA O OSSO",
            "POR FORA DA PELE",
            "AOS POUQUINHOS",
            "SEM REABRIR A CADA ETAPA",
            "CORTE ÓSSEO",
            "PLANEJADO",
            "ENDIREITA",
            "ALONGA",
            "ALONGAMENTO ÓSSEO",
            "PUXA UM PEDAÇO DE OSSO",
            "TRANSPORTE ÓSSEO",
            "FALHA",
            "O RITMO É DA EQUIPE",
            "NADA DE APERTAR PEÇA",
            "POR CONTA PRÓPRIA",
            "COSTUMA SAIR",
            "QUANDO O OSSO CUMPRE SEU PAPEL",
        ],
        "roteiro": [
            "Essa gaiola tem nome: fixador circular, de Ilizarov.",
            "Pinos atravessam até o osso, presos nos anéis.",
            "Ele segura o osso por fora da pele.",
            "Como fica por fora, ajusta aos pouquinhos, sem reabrir a cada etapa.",
            "Endireita, alonga e até puxa um pedaço de osso pra dentro de uma falha.",
            "O ritmo é da equipe: nada de apertar peça por conta própria.",
            "O aparelho costuma sair quando o osso cumpre seu papel.",
            "Manda pra quem se assustou com esse aparelho.",
        ],
        "cta": "Manda pra quem se assustou com esse aparelho.",
        "legenda": (
            "Aquela “gaiola” de metal na perna é o fixador circular tipo Ilizarov, um fixador externo: pinos "
            "que atravessam até o osso, presos nos anéis, seguram o osso por fora da pele enquanto ele cura "
            "ou se reconstrói. Por ficar por fora, dá para ajustar aos poucos, sem reabrir a cada etapa: a "
            "partir de um corte ósseo planejado, ele permite corrigir o ângulo do osso, fazer o alongamento "
            "ósseo e até o transporte ósseo, puxando um segmento do próprio osso para dentro de uma falha. "
            "Ele trata fraturas complexas, deformidades e a discrepância de membro (uma perna mais curta que "
            "a outra), sempre para devolver função, nunca por estética. O ajuste segue um ritmo programado, "
            "orientado pela equipe: não aperte nem mexa nas peças por conta própria e, se um pino parecer "
            "frouxo, comunique logo a equipe. Nos pinos, o cuidado é diário: reação leve na pele é comum, "
            "mas pus, mau cheiro, vermelhidão que cresce ou dor nova pedem que você avise cedo a equipe; com "
            "febre, pronto-socorro. É uma ferramenta precisa e temporária: costuma sair quando o osso cumpre "
            "seu papel."
        ),
    },
    {
        "id": "cf_gesso_placa",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_gesso_placa",
        "gancho": ["GESSO, PLACA", "OU HASTE?"],
        "tela": [
            "SE MEXE DEMAIS, NÃO COLA",
            "QUEM SEGURA?",
            "?",
            "GESSO",
            "IMOBILIZA",
            "PLACA E PARAFUSOS",
            "HASTE",
            "POR DENTRO DO OSSO",
            "FIXADOR",
            "PINOS ATÉ O OSSO",
            "POR FORA",
            "QUEM DECIDE É O CASO",
            "COLOU?",
            "TIRAR A PLACA?",
            "NEM SEMPRE",
            "a decisão é do cirurgião",
        ],
        "roteiro": [
            "Osso quebrado só cola firme se ficar estável. Se mexe demais, não cola.",
            "Então alguém segura o osso enquanto cicatriza.",
            "Pode ser o gesso, que imobiliza. Ou placa e parafusos.",
            "Ou uma haste, por dentro do osso.",
            "Ou o fixador: pinos atravessam até o osso, presos numa estrutura por fora.",
            "Qual deles? Quem decide é o caso, não a moda.",
            "Colou? Tirar a placa nem sempre é necessário.",
            "Manda pra quem tá com gesso, placa, haste ou fixador.",
        ],
        "cta": "Manda pra quem tá com gesso, placa, haste ou fixador.",
        "legenda": (
            "Quem segura o osso quebrado enquanto ele cicatriza? A consolidação óssea precisa de "
            "estabilidade (osso que se mexe demais não cola), e por isso existem o gesso, que imobiliza, e "
            "as placas, hastes e fixadores: a haste fica por dentro do osso, e no fixador externo os pinos "
            "vão até o osso, presos numa estrutura por fora da pele. A escolha não é preferência: quem "
            "decide é o caso. Depois que o osso colou, a retirada da placa e dos parafusos (o material de "
            "síntese) nem sempre é necessária; quando indicada, tem um tempo próprio, e a decisão é do "
            "cirurgião que acompanha o caso, com apoio das radiografias. Dor intensa nova, febre, inchaço "
            "súbito ou membro que parece estar em ângulo diferente: pronto-socorro e avise a equipe, sem "
            "esperar a consulta. Com gesso, dedos roxos, pálidos ou frios, formigamento, inchaço forte ou "
            "dor que cresce apesar do remédio também não esperam: pronto-socorro na hora, avisando a equipe "
            "no caminho."
        ),
    },
    {
        "id": "cf_pseudartrose",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_pseudartrose",
        "gancho": ["CIGARRO ATRASA", "O OSSO A COLAR?"],
        "tela": [
            "CIGARRO",
            "ATRASA",
            "TRIPÉ",
            "FIRMEZA",
            "SANGUE CHEGANDO",
            "NENHUMA INFECÇÃO",
            "NICOTINA",
            "APERTA OS VASOS",
            "MENOS SANGUE E OXIGÊNIO",
            "CURA LENTA OU NENHUMA",
            "A PONTE NÃO FECHA",
            "PONTO QUE MEXE",
            "FALSA JUNTA",
            "PSEUDARTROSE",
            "a fratura que não cola",
            "RISCO MAIOR",
            "ESTABILIZAR MELHOR",
            "ESTIMULAR O OSSO",
            "CASO A CASO",
            "PARAR DE FUMAR",
            "FAZ DIFERENÇA",
        ],
        "roteiro": [
            "Cigarro atrasa o osso a colar? Atrasa.",
            "Pra colar, precisa de um tripé: firmeza, sangue chegando e nenhuma infecção.",
            "A nicotina aperta os vasos: chega menos sangue e oxigênio.",
            "Pouco sangue, cura lenta ou nenhuma.",
            "Às vezes, a ponte não fecha: fica um ponto que mexe. Uma falsa junta.",
            "É a pseudartrose. Quem fuma tem risco maior.",
            "Tem caminho: estabilizar melhor, estimular o osso. E parar de fumar faz diferença.",
            "Manda pra quem fuma e tá esperando o osso colar.",
        ],
        "cta": "Manda pra quem fuma e tá esperando o osso colar.",
        "legenda": (
            "Cigarro atrasa o osso a colar, sim: o tabagismo está entre os fatores que retardam a "
            "consolidação óssea. Para colar, o osso precisa de um tripé: estabilidade, sangue chegando e "
            "nenhuma infecção. A nicotina aperta os vasos e reduz o oxigênio e o sangue que chegam ao osso. "
            "Quando a consolidação falha, vira pseudartrose, a fratura que não cola: o osso fica com "
            "mobilidade onde deveria estar firme, uma 'falsa junta', e quem fuma tem risco maior. Tem "
            "caminho, sempre caso a caso: estabilizar melhor, estimular o osso e, às vezes, refazer o "
            "trecho; parar de fumar durante a recuperação também faz diferença, e vale conversar com a sua "
            "equipe. Dor que persiste no local da fratura meses depois, ou a sensação de que a perna não "
            "sustenta: leve para avaliação com quem trata reconstrução óssea."
        ),
    },
    {
        "id": "cf_pe_torto",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_pe_torto",
        "gancho": ["PÉ TORTO SE", "CORRIGE COM GESSO?"],
        "tela": [
            "PÉ TORTO CONGÊNITO",
            "PRA BAIXO",
            "PRA DENTRO",
            "É COMUM",
            "NÃO É CULPA",
            "GESSOS",
            "aos poucos",
            "MANIPULAÇÃO SUAVE",
            "TROCA O GESSO",
            "GESSO APÓS GESSO",
            "COMEÇAR CEDO",
            "FLEXIBILIDADE DO BEBÊ",
            "ÓRTESE",
            "pra manter",
            "ACOMPANHAMENTO",
            "no crescimento",
        ],
        "roteiro": [
            "O pé torto já nasce virado: pra baixo e pra dentro.",
            "É comum, e não é culpa de nada na gravidez.",
            "Quem corrige? Gessos, aos poucos, começando nas primeiras semanas de vida.",
            "Uma manipulação suave, e o gesso. Troca o gesso, e o pé corrige mais um pouco.",
            "Gesso após gesso. Começar cedo aproveita a flexibilidade do bebê.",
            "Depois, uma órtese pra manter. E o acompanhamento segue no crescimento.",
            "Manda pra quem recebeu esse diagnóstico.",
        ],
        "cta": "Manda pra quem recebeu esse diagnóstico.",
        "legenda": (
            "O pé torto congênito (equinovaro) já nasce com o pé virado para baixo e para dentro. É comum e "
            "não tem relação com algo feito na gestação. O tratamento começa nas primeiras semanas de vida, "
            "com manipulação suave e gessos seriados (método de Ponseti): trocas de gesso que corrigem o pé "
            "aos poucos, em etapas. Começar cedo aproveita a flexibilidade do bebê; depois vem uma órtese de "
            "manutenção, e o acompanhamento segue no crescimento. Com o gesso, dedos roxos, pálidos ou "
            "frios, inchaço forte ou a criança muito agitada e chorando sem parar: isso não espera. "
            "Pronto-socorro na hora, avisando a equipe no caminho."
        ),
    },
    {
        "id": "cf_escoliose",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_escoliose",
        "gancho": ["A COLUNA ENTORTA", "E NÃO DÓI?"],
        "tela": [
            "ESCOLIOSE",
            "COLUNA",
            "COSTUMA NÃO DOER",
            "NO COMEÇO",
            "O SINAL ESTÁ NAS COSTAS",
            "CURVA PRO LADO",
            "E GIRA JUNTO",
            "?",
            "NÃO HÁ PROVA",
            "DE QUE CAUSE ESCOLIOSE",
            "O TESTE",
            "PÉS JUNTOS",
            "JOELHOS ESTICADOS",
            "TRONCO INCLINADO À FRENTE",
            "BRAÇOS SOLTOS",
            "OLHE AS COSTAS POR TRÁS",
            "UM LADO MAIS ALTO",
            "ROTAÇÃO DA COLUNA",
            "SINAL, NÃO DIAGNÓSTICO",
            "LEVE PARA AVALIAÇÃO",
            "COM O ORTOPEDISTA",
            "NO ESTIRÃO",
            "PODE MUDAR MAIS RÁPIDO",
        ],
        "roteiro": [
            "A escoliose costuma não doer no começo. O sinal está nas costas.",
            "A coluna faz uma curva pro lado. E gira junto.",
            "Mochila? Não há prova de que cause escoliose.",
            "O teste: pés juntos, joelhos esticados, tronco inclinado à frente.",
            "Olhe as costas por trás. Um lado mais alto é a rotação da coluna aparecendo.",
            "Sinal, não diagnóstico: leve para avaliação com o ortopedista.",
            "No estirão, a curva pode mudar mais rápido.",
            "Manda pra quem tem filho no estirão.",
        ],
        "cta": "Manda pra quem tem filho no estirão.",
        "legenda": (
            "A escoliose costuma não doer no começo, por isso o sinal é visual: é um desvio em curva da "
            "coluna, visto por trás, e a coluna gira junto. O teste das costas: a criança fica de pé, pés "
            "juntos, e inclina o tronco para a frente com os braços soltos e os joelhos esticados; você olha "
            "as costas por trás. Um lado mais alto que o outro é a rotação da coluna aparecendo, e é sinal, "
            "não diagnóstico. Com o sinal presente, ou na dúvida, leve para avaliação: quem confirma, decide "
            "se pede exame e define a conduta é o ortopedista. No estirão de crescimento, a curva da "
            "escoliose pode mudar mais rápido; em casa, olhe as costas de tempos em tempos. Quanto à "
            "mochila, o peso exagerado causa, sim, dor nas costas e ombros, mas não há prova de que ela "
            "cause escoliose ou deformidade permanente."
        ),
    },
    {
        "id": "cf_quadril_bebe",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_quadril_bebe",
        "gancho": ["O TESTE DO PEZINHO", "NÃO DETECTA ISSO."],
        "tela": [
            "ENCAIXE",
            "DISPLASIA",
            "CABEÇA DO FÊMUR",
            "NÃO ENCAIXA BEM",
            "TESTE DO PEZINHO",
            "NÃO DETECTA",
            "EXAME DO BEBÊ",
            "ÀS VEZES, COM ULTRASSOM",
            "NA TROCA DE FRALDA",
            "DOBRINHAS DA COXA DIFERENTES",
            "PERNA PARECENDO MAIS CURTA",
            "UM LADO QUE ABRE MENOS",
            "NA DÚVIDA",
            "ORTOPEDISTA PEDIÁTRICO",
            "ACHADO CEDO",
            "SUSPENSÓRIO DE PAVLIK",
            "REPOSICIONA O QUADRIL",
            "AO LONGO DE SEMANAS",
            "com acompanhamento de perto",
        ],
        "roteiro": [
            "O quadril é um encaixe.",
            "Na displasia, a cabeça do fêmur não encaixa bem, desde cedo.",
            "O teste do pezinho não detecta.",
            "A avaliação é no exame do bebê, às vezes com ultrassom.",
            "Na troca de fralda, repare: dobrinhas da coxa diferentes, perna parecendo mais curta, um lado que abre menos.",
            "Na dúvida, leve ao ortopedista pediátrico.",
            "Achado cedo, costuma ser tratado com um suspensório que reposiciona o quadril ao longo de semanas.",
            "Manda pra quem tem bebê em casa.",
        ],
        "cta": "Manda pra quem tem bebê em casa.",
        "legenda": (
            "Na displasia do desenvolvimento do quadril, a cabeça do fêmur não se encaixa bem desde cedo, e "
            "o teste do pezinho não detecta isso. A avaliação é clínica e, às vezes, com ultrassom: por isso "
            "o exame do bebê pelo ortopedista faz diferença. Na troca de fralda, observe assimetria nas "
            "pregas (dobrinhas) da coxa, uma perna parecendo mais curta, um lado do quadril que abre menos "
            "ou um clique no quadril. Identificar nos primeiros meses costuma tornar o tratamento mais "
            "simples: achado cedo, costuma ser tratado com o suspensório de Pavlik, um aparelho que "
            "reposiciona o quadril ao longo de semanas, com acompanhamento de perto. Na dúvida, leve ao "
            "ortopedista pediátrico."
        ),
    },
    {
        "id": "cf_placa_crescimento",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_placa_crescimento",
        "gancho": ["ONDE O OSSO", "DA CRIANÇA CRESCE?"],
        "tela": [
            "?",
            "ÁREA DE CARTILAGEM",
            "PLACA DE CRESCIMENTO",
            "fise",
            "MAIS FRÁGIL",
            "OSSO JÁ FORMADO",
            "FRATURA",
            "ACIDENTE GRAVE",
            "FIM DO CRESCIMENTO",
            "DO LADO BOM",
        ],
        "roteiro": [
            "Onde o osso da criança cresce? Numa área de cartilagem, a placa de crescimento.",
            "É por ali que o osso aumenta.",
            "Só que ela é mais frágil que o osso já formado.",
            "Fratura ali pede acompanhamento mais cuidadoso, pro osso crescer alinhado.",
            "Num acidente grave, lesão nessa cartilagem pode deixar a perna mais curta.",
            "Por isso: acompanhar até o fim do crescimento.",
            "Do lado bom: osso de criança costuma colar mais rápido.",
            "Manda pra quem tem criança ativa.",
        ],
        "cta": "Manda pra quem tem criança ativa.",
        "legenda": (
            "O osso da criança cresce pela placa de crescimento (fise), uma área de cartilagem por onde o "
            "osso aumenta, mais frágil que o osso já formado. Por isso, fraturas infantis têm avaliação "
            "própria na ortopedia pediátrica: quando a fratura envolve a placa, o acompanhamento é mais "
            "cuidadoso para o osso crescer alinhado. Depois de um acidente grave, a lesão da cartilagem de "
            "crescimento em quem ainda cresce pode levar a uma discrepância de membro (perna mais curta), e "
            "por isso fraturas importantes pedem acompanhamento até o fim do crescimento. Do lado bom, o "
            "osso da criança costuma consolidar mais rápido que no adulto."
            "\n\n"
            "Na criança, o que parece “só torção” às vezes é uma fratura que não aparece fácil; dor "
            "exatamente sobre o osso, não apoiar o pé ou inchaço importante: avalie, pode precisar de "
            "imagem. Deformidade visível, osso exposto, dormência ou pé/mão muito pálido: emergência, vá ao "
            "pronto-socorro."
        ),
    },
    # ------------------------------------------------------------ lote 4 — 19/10/2026 (COMO FUNCIONA, fim de novembro)
    # "já faz um lote até fim de novembro" (Rafael, 19/10). Mesmo processo do lote 3: fatos SÓ de fonte
    # publicada ou de lote aprovado (lab/lote4/fontes.json; 152 fontes conferidas literalmente), roteirista +
    # verificador adversarial (lote-4-como-funciona) e cena construída + revisor adversarial + correção
    # (cenas-lote4-como-funciona); rótulos de tela só com palavras do roteiro/legenda.
    {
        "id": "cf_discrepancia_causas",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_discrepancia_causas",
        "gancho": ["SUAS PERNAS TÊM", "O MESMO TAMANHO?"],
        "tela": [
            "MILÍMETROS",
            "BEM TOLERADA",
            "?",
            "DE NASCENÇA",
            "ACIDENTE GRAVE",
            "ÀS VEZES",
            "NA INFÂNCIA",
            "LESÃO",
            "CARTILAGEM",
            "DE CRESCIMENTO",
            "INFECÇÃO NO OSSO",
            "A DIFERENÇA PODE CRESCER",
            "COM A CRIANÇA",
            "MANCAR QUE APARECEU OU PIOROU",
            "DIFERENÇA QUE AUMENTA RÁPIDO",
            "PROCURE AVALIAÇÃO",
        ],
        "roteiro": [
            "Quase todo mundo tem uma perna milímetros diferente da outra.",
            "Pequena assim, costuma ser bem tolerada. E a maior vem de onde?",
            "Pode ser de nascença. Ou de acidente grave: às vezes, o osso cola encurtado.",
            "Na infância, lesão na cartilagem de crescimento ou infecção no osso podem afetar o crescimento.",
            "A diferença pode crescer com a criança.",
            "Mancar que apareceu ou piorou, ou diferença que aumenta rápido na criança: procure avaliação.",
            "Manda pra quem notou uma perna mais curta.",
        ],
        "cta": "Manda pra quem notou uma perna mais curta.",
        "legenda": (
            "Quase todo mundo tem uma perna milímetros diferente da outra, e pequenas diferenças costumam "
            "ser bem toleradas. Uma perna mais curta que a outra (discrepância de membro, ou anisomelia) "
            "pode ser de nascença ou vir de fratura, infecção antiga ou doença. Traumas de alta energia às "
            "vezes fazem o osso consolidar encurtado, ou lesam a cartilagem de crescimento em quem ainda "
            "cresce: por isso, fraturas importantes pedem acompanhamento até o fim do crescimento. Na "
            "infância, a osteomielite (infecção no osso) também pode alterar o crescimento do osso, e há "
            "diferenças que crescem com a criança. Saber a origem importa: o tamanho da diferença, a causa e "
            "o quanto ela afeta a marcha mudam a conduta, e a escanometria mostra no milímetro o comprimento "
            "real de cada osso. Mancar que apareceu ou piorou, dor no quadril ou na coluna, ou diferença que "
            "aumenta rápido na criança: procure avaliação."
        ),
    },
    {
        "id": "cf_cotovelo_baba",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_cotovelo_baba",
        "gancho": ["NÃO MEXE O BRAÇO", "DEPOIS DO PUXÃO?"],
        "tela": [
            "PUXÃO PELA MÃO",
            "NÃO QUER MEXER",
            "COTOVELO DE BABÁ",
            "PRONAÇÃO DOLOROSA",
            "NA MÃO",
            "NO COTOVELO",
            "UM LIGAMENTO",
            "ESCORREGA",
            "BRAÇO ESTICADO",
            "AO LADO DO CORPO",
            "SEM INCHAÇO APARENTE",
            "NÃO PUXE NEM FORCE",
            "PROCURE AVALIAÇÃO",
            "A CORREÇÃO É COM O ORTOPEDISTA",
            "PELAS AXILAS",
            "NÃO PELAS MÃOS",
            "OU PULSOS",
            "AJUDA A PREVENIR",
        ],
        "roteiro": [
            "Um puxão pela mão. A criança chora e não quer mexer o braço.",
            "Tem nome: cotovelo de babá, ou pronação dolorosa.",
            "O puxão foi na mão. Mas, lá no cotovelo, um ligamento escorrega.",
            "O braço fica esticado, ao lado do corpo, sem inchaço aparente.",
            "Não puxe nem force. Procure avaliação: a correção é com o ortopedista.",
            "Levantar pelas axilas, e não pelas mãos ou pulsos, ajuda a prevenir.",
            "Manda pra quem cuida de criança pequena.",
        ],
        "cta": "Manda pra quem cuida de criança pequena.",
        "legenda": (
            "A pronação dolorosa, o “cotovelo de babá”, é comum em crianças pequenas e acontece quando se "
            "puxa a criança pela mão ou pelo braço: um ligamento “escorrega” no cotovelo. A criança chora, "
            "deixa o braço esticado ao lado do corpo e não quer mexer, sem inchaço aparente. Não puxe nem "
            "force: evite tracionar de novo e procure avaliação. A redução deve ser feita por quem sabe, "
            "após avaliar: a correção é com o ortopedista. Levantar a criança pelas axilas, e não pelas mãos "
            "ou pulsos, ajuda a prevenir."
            "\n\n"
            "Se a criança caiu sobre a mão ou o braço e há deformidade, muito inchaço, dormência ou mão "
            "pálida/fria: pronto-socorro sem demora."
        ),
    },
    {
        "id": "cf_quando_pisar",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_quando_pisar",
        "gancho": ["QUANDO EU POSSO", "VOLTAR A PISAR?"],
        "tela": [
            "?",
            "NÃO TEM DATA FIXA",
            "FIXAÇÃO",
            "QUANTO O OSSO COLOU",
            "CALO ÓSSEO",
            "RESISTÊNCIA",
            "CARGA",
            "PROGRESSIVO",
            "NA DOSE LIBERADA",
            "AVISA O OSSO",
            "ESTÍMULO MECÂNICO",
            "ELE É NECESSÁRIO",
            "REPOUSO DEMAIS",
            "ENFRAQUECE",
            "ALÉM DA LIBERADA",
            "QUEM LIBERA É A EQUIPE",
            "CONSOLIDAÇÃO",
            "RAIO-X",
            "NÃO A CORAGEM",
        ],
        "roteiro": [
            "Quando volto a pisar? Não tem data fixa.",
            "Depende da fixação e do quanto o osso colou.",
            "Na fratura, nasce um calo que vai ganhando resistência.",
            "A carga acompanha: o retorno é progressivo, conforme o osso evolui.",
            "Pisar na dose liberada avisa o osso de que ele é necessário.",
            "Repouso demais enfraquece. Carga além da liberada pode comprometer o resultado.",
            "Quem libera é a equipe, com o raio-X. Não a coragem.",
            "Manda pra quem vai voltar a pisar.",
        ],
        "cta": "Manda pra quem vai voltar a pisar.",
        "legenda": (
            "Voltar a pisar depois de uma cirurgia de fratura não tem data fixa no calendário: a liberação "
            "de carga é individual e depende da estabilidade da fixação e do estágio de consolidação (o "
            "quanto o osso já colou). No lugar da fratura, o corpo forma o calo ósseo, que vai ganhando "
            "resistência com o tempo, e as radiografias seriadas mostram a evolução e indicam quando liberar "
            "carga e movimento. O retorno é progressivo, guiado por quem conhece a fixação usada, e a carga "
            "controlada “avisa” o osso de que ele é necessário: o estímulo mecânico participa da "
            "consolidação. Repouso demais enfraquece músculo e osso, e antecipar carga por conta própria "
            "pode comprometer o resultado; por isso, quem define o quanto pisar é o plano de tratamento, não "
            "a coragem."
            "\n\n"
            "Dor intensa nova, febre, inchaço súbito ou membro que parece estar em ângulo diferente: "
            "pronto-socorro e avise a equipe, sem esperar a consulta."
        ),
    },
    {
        "id": "cf_crianca_mancando",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_crianca_mancando",
        "gancho": ["CRIANÇA MANCANDO?", "NÃO É MANHA."],
        "tela": [
            "CLAUDICAÇÃO",
            "NÃO É MANHA",
            "O CORPO PROTEGENDO ALGO",
            "FOGE DE UMA DOR",
            "COMPENSA UMA FRAQUEZA",
            "SEMPRE SE AVALIA",
            "DESDE QUANDO?",
            "DÓI?",
            "FEBRE?",
            "NÃO MELHORA",
            "DOR QUE ACORDA À NOITE",
            "INCHAÇO",
            "APRESSAM A CONSULTA",
            "MANCAR",
            "FEBRE",
            "PEDE PRESSA",
            "PODE SER INFECÇÃO NA ARTICULAÇÃO",
            "NÃO APOIA A PERNA",
            "CHORA AO MEXER",
            "A PRESSA AUMENTA",
            "FEBRE E MANQUEIRA JUNTAS",
            "NO MESMO DIA",
        ],
        "roteiro": [
            "Mancar não é manha: é o corpo protegendo algo.",
            "Foge de uma dor ou compensa uma fraqueza. Criança mancando sempre se avalia.",
            "Repare: desde quando, se dói, se veio febre.",
            "Mancar que não melhora, dor que acorda à noite ou inchaço apressam a consulta.",
            "Mancar com febre pede pressa: pode ser infecção na articulação.",
            "Não apoia a perna, chora ao mexer? A pressa aumenta.",
            "Febre e manqueira juntas: procure atendimento no mesmo dia.",
            "Manda pra quem viu o filho mancar.",
        ],
        "cta": "Manda pra quem viu o filho mancar.",
        "legenda": (
            "Criança mancando (claudicação), na ortopedia pediátrica, sempre se avalia: manqueira não é "
            "manha, é o corpo protegendo algo, fugindo de uma dor ou compensando uma fraqueza. As causas "
            "mudam com a idade, de um sapato apertado a questões no quadril ou joelho que pedem mais pressa; "
            "observar há quanto tempo manca, se há dor, se veio febre e se é sempre do mesmo lado ajuda o "
            "médico. Mancar que não melhora, dor que acorda a criança à noite, febre, inchaço ou perda de "
            "movimento apressam a consulta. Mancar com febre é a combinação que pede pressa: uma das causas "
            "é uma infecção dentro da articulação, e articulação infectada é das poucas urgências da "
            "ortopedia pediátrica que não esperam. Reforçam a urgência: a criança não quer dobrar nem apoiar "
            "a perna, chora ao mexerem na articulação e fica protegendo o membro. Com febre e manqueira "
            "juntas, procure atendimento no mesmo dia."
        ),
    },
    {
        "id": "cf_fisioterapia",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_fisioterapia",
        "gancho": ["O OSSO ALONGA.", "E A ARTICULAÇÃO?"],
        "tela": [
            "FIXADOR",
            "CERCA DE UM MILÍMETRO POR DIA",
            "OSSO NOVO",
            "ARTICULAÇÃO",
            "NÃO GOSTAM DE FICAR PARADOS",
            "PODE ENRIJECER",
            "MÚSCULO",
            "ENCOLHER",
            "GANHO",
            "RIGIDEZ",
            "FISIOTERAPIA",
            "DESDE O INÍCIO",
            "MOVIMENTO",
            "CARGA",
            "NA DOSE CERTA",
            "SOLTA",
            "FORTALECEM O OSSO",
            "TREINO PESADO",
            "UM POUCO TODO DIA",
            "GUIADO PELA EQUIPE",
        ],
        "roteiro": [
            "No alongamento, o fixador afasta as pontas do osso cerca de um milímetro por dia.",
            "Osso novo e articulação não gostam de ficar parados.",
            "Parada, a articulação pode enrijecer. E o músculo, encolher.",
            "Aí a rigidez rouba parte do ganho da cirurgia.",
            "Fisioterapia desde o início.",
            "Movimento e carga, na dose certa, mantêm a articulação solta e fortalecem o osso.",
            "Nada de treino pesado: um pouco todo dia, guiado pela equipe.",
            "Manda pra quem acha que fisioterapia fica pra depois.",
        ],
        "cta": "Manda pra quem acha que fisioterapia fica pra depois.",
        "legenda": (
            "No alongamento ósseo, o fixador externo afasta as partes do osso cerca de um milímetro por dia, "
            "e a fisioterapia faz parte do plano desde o início, junto com a higiene dos pinos e o ritmo de "
            "ajuste. O motivo: osso novo e articulação não gostam de ficar parados; movimento e carga na "
            "dose certa, apoiando o quanto foi combinado, mantêm a articulação solta e fortalecem o osso. "
            "Quem pula essa parte corre o risco de a articulação enrijecer e de o músculo encolher, e aí a "
            "rigidez rouba parte do ganho que a cirurgia deu. O segredo não é treino pesado: é constância, "
            "um pouco todo dia, guiado pela equipe, e a fisioterapia continua depois que o fixador sai. Nos "
            "dias de ajuste, sensação de pressão e dor muscular são comuns. Dor que dispara de repente, não "
            "cede com a medicação ou vem com vermelhidão: avise a equipe; com febre, pronto-socorro."
        ),
    },
    {
        "id": "cf_pernas_x_o",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_pernas_x_o",
        "gancho": ["PERNA EM O", "QUE VIRA X?"],
        "tela": [
            "PERNA TORTA",
            "QUASE SEMPRE É FASE",
            "CRONOGRAMA",
            "ATÉ POR VOLTA DOS 2 ANOS",
            "ARQUEADA PARA FORA",
            "PERNA EM O",
            "VARO",
            "INVERTE",
            "DOS 3 AOS 4 ANOS",
            "EM X",
            "VALGO",
            "POR VOLTA DOS 6 A 7 ANOS",
            "COSTUMA ALINHAR SOZINHA",
            "AS DUAS MUDAM JUNTAS",
            "DESENVOLVIMENTO",
            "O ALERTA",
            "SÓ DE UM LADO",
            "DÓI",
            "PIORA EM VEZ DE ALINHAR",
            "VALE AVALIAR",
            "PODE TER UMA CAUSA",
            "RAQUITISMO",
        ],
        "roteiro": [
            "Perna torta na criança? Quase sempre é fase, com cronograma.",
            "Até uns dois anos, é comum arquear pra fora: perna de cowboy.",
            "Depois, inverte: por volta dos três, quatro anos, vira um X.",
            "Lá pelos seis, sete anos, costuma alinhar sozinha.",
            "As duas mudam juntas? Costuma ser desenvolvimento.",
            "O alerta: só de um lado, dói, ou piora em vez de alinhar.",
            "Aí vale avaliar: pode ter uma causa, como raquitismo.",
            "Manda pra quem tá achando a perna do filho torta.",
        ],
        "cta": "Manda pra quem tá achando a perna do filho torta.",
        "legenda": (
            "Perna torta na criança quase sempre é fase, e tem cronograma: até por volta dos 2 anos é comum "
            "a perna arqueada para fora (varo), a perna em O; dos 3 aos 4 anos ela inverte e fica em X "
            "(valgo); e por volta dos 6 a 7 anos costuma alinhar sozinha. Pernas que mudam juntas costumam "
            "ser desenvolvimento, e o mais importante não é uma foto isolada, e sim como a perna muda ao "
            "longo dos meses: fotos de frente, pés juntos, ajudam a perceber se está alinhando ou piorando."
            "\n\n"
            "O alerta é quando a curvatura é muito acentuada, só de um lado, vem com dor ou mancar, piora em "
            "vez de alinhar ou persiste depois dos 6 a 7 anos: aí vale avaliar na ortopedia pediátrica. Às "
            "vezes há uma causa, como o raquitismo: por isso avaliar importa."
        ),
    },
    {
        "id": "cf_quanto_tempo",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_quanto_tempo",
        "gancho": ["QUANTO TEMPO", "COM O FIXADOR?"],
        "tela": [
            "NO ALONGAMENTO",
            "PAUSA",
            "alguns dias",
            "ALONGAMENTO",
            "1 MM",
            "por dia",
            "QUANTO MAIOR",
            "A CORREÇÃO",
            "MAIS DIAS",
            "A PARTE CURTA",
            "CONSOLIDAÇÃO",
            "A PARTE LONGA",
            "AGUENTAR CARGA",
            "NÃO DÁ PRA APRESSAR",
            "IDADE",
            "SAÚDE",
            "ALIMENTAÇÃO",
            "CIGARRO",
            "MUDAM A VELOCIDADE",
            "APARELHO SAI",
            "GANHANDO",
            "RESISTÊNCIA",
            "por meses",
            "PRAZO ÚNICO NÃO EXISTE",
            "RAIO-X",
        ],
        "roteiro": [
            "Quanto tempo com o fixador, no alongamento? Primeiro, alguns dias de pausa.",
            "Depois, cerca de um milímetro por dia: quanto maior a correção, mais dias.",
            "É a parte curta.",
            "A longa é a consolidação: o osso novo endurece pra aguentar carga. Não dá pra apressar.",
            "Idade, saúde, alimentação e cigarro mudam a velocidade.",
            "O aparelho sai, e o osso segue ganhando resistência por meses.",
            "Prazo único não existe. O raio-X mostra o caminho.",
            "Manda pra quem tá contando os dias.",
        ],
        "cta": "Manda pra quem tá contando os dias.",
        "legenda": (
            "A resposta honesta para “quanto tempo fico com o fixador externo?” é “depende”, mas tem lógica. "
            "No alongamento ósseo e na reconstrução, depois de alguns dias de pausa (a latência), as pontas "
            "do osso são afastadas cerca de 1 mm por dia: quanto maior a correção, mais dias nessa fase, que "
            "é a parte curta do tratamento. A parte longa é a consolidação, quando o osso novo endurece o "
            "suficiente para aguentar carga, e isso não se apressa: idade, saúde, nutrição e tabagismo mudam "
            "a velocidade. Mesmo depois que o aparelho sai, o osso novo segue ganhando resistência por "
            "meses; não existe prazo único, e quem mostra o caminho é a evolução do osso nas radiografias "
            "seriadas, num acompanhamento de perto. Durante "
            "o tratamento, dor intensa em repouso, dormência que avança ou sinais de infecção nos pinos "
            "pedem pronto-socorro, avisando a equipe; depois da retirada, dor nova ou insegurança para "
            "apoiar o peso: volte para reavaliação antes de forçar."
        ),
    },
    {
        "id": "cf_osgood_sever",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_osgood_sever",
        "gancho": ["JOELHO E CALCANHAR", "DOENDO NO ESPORTE?"],
        "tela": [
            "CALCANHAR",
            "DOENÇA DE SEVER",
            "ÁREA DE CRESCIMENTO",
            "INFLAMAÇÃO",
            "ABAIXO DO JOELHO",
            "ESTIRÃO",
            "OSGOOD-SCHLATTER",
            "O QUE AJUDA",
            "EQUILIBRAR",
            "TREINO",
            "DESCANSO",
            "GELO APÓS A ATIVIDADE",
            "ALONGAR",
            "COXA",
            "PANTURRILHA",
            "SE A DOR PERSISTE",
            "LIMITA O ESPORTE",
            "TRAVA O JOELHO",
            "VALE AVALIAR",
            "ORTOPEDIA PEDIÁTRICA",
        ],
        "roteiro": [
            "Dor no calcanhar da criança que treina? Costuma ser a doença de Sever.",
            "Ali, o osso tem uma área de crescimento. É ela que inflama.",
            "Dor abaixo do joelho, no estirão? Costuma ser Osgood-Schlatter.",
            "O que ajuda: equilibrar treino e descanso, gelo após a atividade.",
            "E alongar: a coxa, pro joelho; a panturrilha, pro calcanhar.",
            "Com esses cuidados, costumam melhorar.",
            "Se a dor persiste, limita o esporte ou trava o joelho, vale avaliar.",
            "Manda pra quem tem filho que treina.",
        ],
        "cta": "Manda pra quem tem filho que treina.",
        "legenda": (
            "Dor no calcanhar da criança ou do adolescente que treina costuma ser a doença de Sever: uma "
            "inflamação na região de crescimento do calcâneo. Já a dor logo abaixo da patela, em quem treina "
            "no período do estirão, costuma ser a doença de Osgood-Schlatter, em geral benigna. Nas duas, o "
            "que ajuda é ajustar a carga: equilibrar treino e descanso, gelo após a atividade e alongar a "
            "coxa (no Osgood-Schlatter) ou alongar a panturrilha (no Sever). Com esses cuidados, costumam "
            "melhorar. Dor que persiste, que atrapalha o esporte, que não melhora ou que trava o joelho "
            "merece avaliação na ortopedia pediátrica."
        ),
    },
    # ------------------------------------------------------------ lote 5 — 24/10/2026 (all-in COMO FUNCIONA, depois de 25/11)
    # "já vamos adiantar aí e rodar o motor para poder fazer mais coisa" (Rafael, 24/10, depois do all-in).
    # Pauta por 3 ângulos (acervo, dados de desempenho, perguntas do público) + editor; fatos SÓ de fonte
    # publicada ou de lote aprovado (lab/lote5/fontes.json; 147 trechos conferidos mecanicamente, com controle
    # positivo); roteirista + verificador adversarial (lote-5-como-funciona); tipo de chamada SORTEADO antes
    # de qualquer dado (semente lote5-cta-2026-10-24: A universal / B situacional); cena construída + revisor
    # adversarial + correção (cenas-lote5-como-funciona). Lição dos dados: o gancho é o único texto no quadro 0.
    {
        "id": "cf_regra_milimetro",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_regra_milimetro",
        "gancho": ["1 MM POR DIA.", "POR QUE NÃO MAIS?"],
        "tela": [
            "RÁPIDO DEMAIS",
            "cerca de",
            "1 MM POR DIA",
            "PEQUENOS AJUSTES",
            "DEVAGAR DEMAIS",
            "RITMO CERTO",
            "PELA EQUIPE",
            "TECIDO",
            "SÓ ESTICA",
            "ENDURECE",
            "ANTES DA HORA",
            "OSSO NOVO",
            "PONTE",
            "ACOMPANHADO",
            "DE PERTO",
            "O OSSO NOVO NÃO SE FORMA",
            "DE PROPÓSITO",
            "TRAVA A CORREÇÃO",
            "NÃO EXISTE",
            "PILOTO AUTOMÁTICO",
        ],
        "roteiro": [
            "Alongar o osso mais rápido? O osso novo não se forma: o tecido só estica.",
            "Por isso, cerca de um milímetro por dia, em pequenos ajustes. Devagar de propósito.",
            "E devagar demais também atrapalha: o osso endurece antes da hora e trava a correção.",
            "No ritmo certo, o corpo preenche o vão com osso novo: uma ponte.",
            "O ritmo é acompanhado de perto pela equipe.",
            "Não existe piloto automático.",
            "Manda pra quem tá no alongamento ósseo e acha devagar.",
        ],
        "cta": "Manda pra quem tá no alongamento ósseo e acha devagar.",
        "legenda": (
            "No alongamento ósseo (por exemplo, diante de uma discrepância de membro), o fixador externo "
            "afasta as pontas do osso cerca de 1 mm por dia, em pequenos ajustes ao longo do dia. É a "
            "osteogênese por distração: quando se separam lentamente as duas pontas de um osso, o corpo "
            "preenche o vão com osso novo. Rápido demais, o osso novo não se forma e o tecido só estica; "
            "devagar demais, ele endurece antes da hora e trava a correção. Por isso, a formação do osso "
            "novo é acompanhada de perto, e o ajuste segue um ritmo programado, orientado pela equipe: não "
            "aperte nem mexa nas peças por conta própria."
            "\n\n"
            "Ao longo do tratamento, dor intensa e progressiva não é esperada: é caso de contato precoce com "
            "a equipe."
        ),
    },
    {
        "id": "cf_retirada_fixador",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_retirada_fixador",
        "gancho": ["COMO SE TIRA", "ESSA GAIOLA?"],
        "tela": [
            "FIXADOR EXTERNO",
            "NÃO SE FAZ EM CASA",
            "PROCEDIMENTO DA EQUIPE",
            "EM GERAL É RÁPIDO",
            "MUITAS VEZES COM SEDAÇÃO LEVE",
            "APARELHO SAI",
            "FUROS DOS PINOS",
            "CICATRIZAM COM O TEMPO",
            "OSSO NOVO",
            "MAIS FRÁGIL",
            "OSSO MADURO",
            "GANHANDO RESISTÊNCIA",
            "POR MESES",
            "CARGA VOLTA AOS POUCOS",
            "IMPACTO E TORÇÃO",
            "ESPERAM A LIBERAÇÃO",
            "RETA FINAL",
            "LINHA DE CHEGADA",
        ],
        "roteiro": [
            "Como se tira essa gaiola? Em casa, não: é procedimento da equipe.",
            "Em geral é rápido, muitas vezes com sedação leve.",
            "O aparelho sai. Os furos dos pinos cicatrizam com o tempo.",
            "Mas o osso novo, mais frágil que o maduro, segue ganhando resistência por meses.",
            "Carga volta aos poucos. Impacto e torção esperam a liberação.",
            "É a reta final, ainda não é a linha de chegada.",
            "Manda pra quem acha que tirar o fixador encerra o tratamento.",
        ],
        "cta": "Manda pra quem acha que tirar o fixador encerra o tratamento.",
        "legenda": (
            "No alongamento ósseo e na reconstrução com fixador externo, a retirada do aparelho é "
            "procedimento da equipe, em ambiente adequado, conforme o caso: não se faz em casa. Em geral é "
            "rápido, muitas vezes com sedação leve, e os furos dos pinos cicatrizam com o tempo, com "
            "curativo simples, do jeito que a equipe orientar. Mas o osso novo (o regenerado, o osso "
            "recém-formado) ainda é mais frágil que o osso maduro e segue ganhando resistência por meses: "
            "por isso alguns casos usam órtese ou carga controlada. Carga e atividade voltam aos poucos, no "
            "ritmo que a equipe orienta, e a fisioterapia continua; impacto e torção esperam a liberação por "
            "etapas. É a reta final, ainda não é a linha de chegada: o tratamento não termina no dia em que o "
            "fixador sai."
            "\n\n"
            "Dor nova depois da retirada, ou insegurança para apoiar o peso: volte para reavaliação antes de "
            "forçar."
        ),
    },
    {
        "id": "cf_dor_alongamento",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_dor_alongamento",
        "gancho": ["ALONGAR O OSSO", "DÓI?"],
        "tela": [
            "DESCONFORTO",
            "MANEJO",
            "DIAS DE AJUSTE",
            "PRESSÃO",
            "DOR MUSCULAR",
            "SÃO COMUNS",
            "ANALGESIA E FISIOTERAPIA",
            "DESDE O INÍCIO",
            "EM CAMADAS",
            "MEDICAÇÃO EM HORÁRIOS CERTOS",
            "ALONGAMENTO MUSCULAR",
            "POSICIONAMENTO",
            "SONO CUIDADO",
            "META DE TRATAMENTO",
            "DISPARA DE REPENTE",
            "NÃO CEDE COM A MEDICAÇÃO",
            "AVISE A EQUIPE",
            "COM FEBRE, PRONTO-SOCORRO",
            "DOR SE CONVERSA",
            "NÃO SE AGUENTA",
        ],
        "roteiro": [
            "Alongar o osso dói? Existe desconforto, sim. E existe manejo.",
            "Nos dias de ajuste, pressão e dor muscular são comuns.",
            "Analgesia e fisioterapia, desde o início.",
            "Em camadas: medicação em horários certos, alongamento muscular, posicionamento e sono cuidado.",
            "Dor controlada é meta de tratamento, não luxo.",
            "Dor que dispara de repente ou não cede com a medicação: avise a equipe. Com febre, pronto-socorro.",
            "Dor se conversa, não se aguenta.",
            "Manda pra quem vai começar e tem essa dúvida calada.",
        ],
        "cta": "Manda pra quem vai começar e tem essa dúvida calada.",
        "legenda": (
            "A pergunta que abre quase toda conversa sobre alongamento ósseo na discrepância de membro é uma "
            "só: dói? Algum desconforto pode aparecer, sobretudo na fase de distração: nos dias de ajuste do "
            "fixador externo, sensação de pressão e dor muscular são comuns. Analgesia planejada e "
            "fisioterapia fazem parte do plano desde o início, e o manejo é em camadas: medicação em "
            "horários certos, alongamento muscular, posicionamento e sono cuidado. Dor controlada é meta de "
            "tratamento, não luxo, e dor se conversa, não se aguenta."
            "\n\n"
            "Dor que dispara de repente ou não cede com a medicação: avise a equipe; com febre, "
            "pronto-socorro. Durante o tratamento, dor intensa em repouso, dormência que avança ou sinais de "
            "infecção nos pinos pedem pronto-socorro, avisando a equipe."
        ),
    },
    {
        "id": "cf_dor_alongamento2",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_dor_alongamento2",
        "gancho": ["ALONGAR O OSSO", "DÓI?"],
        "tela": [
            "DESCONFORTO",
            "MANEJO",
            "DIAS DE AJUSTE",
            "PRESSÃO",
            "DOR MUSCULAR",
            "SÃO COMUNS",
            "ANALGESIA E FISIOTERAPIA",
            "DESDE O INÍCIO",
            "EM CAMADAS",
            "MEDICAÇÃO EM HORÁRIOS CERTOS",
            "ALONGAMENTO MUSCULAR",
            "POSICIONAMENTO",
            "SONO CUIDADO",
            "META DE TRATAMENTO",
            "DISPARA DE REPENTE",
            "NÃO CEDE COM A MEDICAÇÃO",
            "PRONTO-SOCORRO NA HORA",
            "AVISE A EQUIPE NO CAMINHO",
            "DOR SE CONVERSA",
            "NÃO SE AGUENTA",
        ],
        "roteiro": [
            "Alongar o osso dói? Existe desconforto, sim. E existe manejo.",
            "Nos dias de ajuste, pressão e dor muscular são comuns.",
            "Analgesia e fisioterapia, desde o início.",
            "Em camadas: medicação em horários certos, alongamento muscular, posicionamento e sono cuidado.",
            "Dor controlada é meta de tratamento, não luxo.",
            "Dor que dispara de repente ou não cede com a medicação: pronto-socorro na hora, e avise a equipe no caminho.",
            "Dor se conversa, não se aguenta.",
            "Manda pra quem vai começar e tem essa dúvida calada.",
        ],
        "cta": "Manda pra quem vai começar e tem essa dúvida calada.",
        "legenda": (
            "A pergunta que abre quase toda conversa sobre alongamento ósseo na discrepância de "
            "membros é uma só: dói? Existe desconforto, sim, sobretudo nos dias de ajuste do "
            "fixador externo: sensação de pressão e dor muscular são comuns. Analgesia planejada e "
            "fisioterapia fazem parte do plano desde o início, e o manejo é em camadas: medicação "
            "em horários certos, alongamento muscular, posicionamento e sono cuidado. Dor "
            "controlada é meta de tratamento, não luxo, e dor se conversa, não se aguenta.\n\nDor "
            "que dispara de repente, que não cede com a medicação ou que é intensa em repouso, "
            "dormência que avança, febre, ou pinos com vermelhidão que aumenta, calor ou secreção "
            "diferente do habitual? Vá ao pronto-socorro na hora. Um sinal só já basta. Avise a "
            "equipe no caminho."
        ),
    },
    {
        "id": "cf_corrigir_e_alongar",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_corrigir_e_alongar",
        "gancho": ["PERNA ARQUEADA E", "14 CM MAIS CURTA"],
        "tela": [
            "Caso real da literatura",
            "tratado por outra equipe",
            "ilustração esquemática",
            "ARQUEADA",
            "14 cm",
            "infecção no osso",
            "INFÂNCIA",
            "AOS 24 ANOS",
            "chegou ao hospital mancando",
            "fixador de Ilizarov",
            "AS DUAS COISAS",
            "ENDIREITOU",
            "E ALONGOU",
            "1 MM",
            "por dia",
            "4 MESES",
            "PLACA EXTERNA",
            "15 MESES DEPOIS",
            "O CUSTO HONESTO",
            "neste caso: rigidez no tornozelo",
            "duas infecções no trajeto dos pinos",
            "tratadas com antibiótico",
            "cada caso é único",
            "Hong e colaboradores, 2023",
        ],
        "roteiro": [
            "Perna arqueada e catorze centímetros mais curta. Caso real.",
            "A causa: uma infecção no osso, na infância.",
            "Aos vinte e quatro anos, chegou ao hospital mancando.",
            "O fixador de Ilizarov fez as duas coisas: endireitou e alongou.",
            "Um milímetro por dia, por quatro meses.",
            "Uma placa externa discreta substituiu o aparelho até o osso firmar.",
            "A placa saiu quinze meses depois. O custo honesto: rigidez no tornozelo.",
            "Manda pra quem não sabia que o mesmo aparelho endireita e alonga.",
        ],
        "cta": "Manda pra quem não sabia que o mesmo aparelho endireita e alonga.",
        "legenda": (
            "Uma infecção no osso na infância deixou a perna dele arqueada e 14 cm mais curta, uma "
            "discrepância de membro: caso real da literatura médica, publicado e tratado por outra equipe "
            "(Hong e colaboradores, 2023), contado em ilustração esquemática, sem imagens do paciente. A "
            "osteomielite (infecção no osso) na infância pode alterar o crescimento do osso; aos 24 anos, "
            "ele chegou ao hospital mancando."
            "\n\n"
            "O fixador circular de Ilizarov endireitou e alongou a perna (1 mm por dia, por 4 meses); "
            "depois, uma placa externa de perfil baixo substituiu o aparelho volumoso até o osso firmar, e a "
            "placa foi retirada 15 meses depois. Neste caso, houve um custo honesto: rigidez no tornozelo e "
            "duas infecções no trajeto dos pinos, tratadas com antibiótico."
            "\n\n"
            "Cada caso é único: este é o relato de um paciente, publicado pelos médicos que o trataram; não "
            "é promessa de resultado. Nos pinos do "
            "fixador, o cuidado é diário: reação leve na pele é comum, mas pus, mau cheiro, vermelhidão que "
            "cresce ou dor nova pedem que você avise cedo a equipe; com febre, pronto-socorro."
            "\n\n"
            "Fonte: Hong P, Ding Y, Xu R, Rai S, Liu R, Li J. Medicina (Kaunas), 2023;59(2):262."
        ),
    },
    {
        "id": "cf_refratura",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "reconstrucao",
        "cena": "cf_refratura",
        "gancho": ["QUEBROU DE NOVO", "NO MESMO LUGAR?"],
        "tela": [
            "MESMO LUGAR",
            "INVESTIGAÇÃO DA CAUSA",
            "ANTES DE TRATAR IGUAL",
            "REFRATURA",
            "quebrar o mesmo osso de novo",
            "TRÊS POSSÍVEIS CAUSAS",
            "ESTABILIDADE DA FIXAÇÃO",
            "FATORES DO PACIENTE",
            "RETORNO À CARGA",
            "ESPORTE",
            "ANTES DA HORA",
            "NOVA FRATURA",
            "O TRATAMENTO É INDIVIDUALIZADO",
            "REVISÃO DA FIXAÇÃO",
            "ENXERTO ÓSSEO",
            "em casos selecionados",
            "FIXADOR EXTERNO",
        ],
        "roteiro": [
            "Quebrou o mesmo osso, no mesmo lugar? Antes de tratar igual, se investiga a causa.",
            "Na refratura, três possíveis causas entram na conta.",
            "A estabilidade da fixação. Os fatores do paciente. E o momento de voltar à carga.",
            "Voltar ao esporte antes da hora aumenta a chance de nova fratura no mesmo lugar.",
            "O tratamento é individualizado.",
            "Pode envolver revisão da fixação, enxerto ósseo e, em casos selecionados, fixador externo.",
            "Manda pra quem quebrou o mesmo osso duas vezes.",
        ],
        "cta": "Manda pra quem quebrou o mesmo osso duas vezes.",
        "legenda": (
            "Refratura, quebrar o mesmo osso de novo, pede investigação da causa: estabilidade da fixação, "
            "fatores do paciente (como tabagismo e diabetes) e o momento do retorno à carga entram na conta. "
            "Por isso se investiga antes de simplesmente tratar de novo do mesmo jeito. Na volta ao esporte "
            "depois de uma fratura, a consolidação (o osso colar) é só o começo: músculo, movimento e "
            "confiança também precisam voltar, e voltar antes da hora aumenta a chance de nova fratura no "
            "mesmo lugar. O tratamento é individualizado e pode envolver revisão da fixação, enxerto ósseo "
            "e, em casos selecionados, reconstrução com fixador externo."
            "\n\n"
            "Dor intensa nova, febre, inchaço súbito ou membro que parece estar em ângulo diferente: "
            "pronto-socorro e avise a equipe. Não espere a consulta."
        ),
    },
    {
        "id": "cf_fratura_estresse",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_fratura_estresse",
        "gancho": ["OSSO QUEBRA", "SEM QUEDA?"],
        "tela": [
            "SEM QUEDA",
            "TREINO",
            "AOS POUCOS",
            "SEM UMA PANCADA",
            "ÚNICA",
            "FRATURA POR ESTRESSE",
            "DOR",
            "ATIVIDADE",
            "REPOUSO",
            "MESMO PONTO",
            "A CADA TREINO",
            "MERECE AVALIAÇÃO",
            "ORTOPEDIA PEDIÁTRICA",
            "DOR É AVISO",
            "NÃO TROFÉU",
            "AUMENTAR O TREINO AOS POUCOS",
            "DESCANSO",
            "PREVINE BOA PARTE",
        ],
        "roteiro": [
            "Dá pra trincar um osso sem nenhuma queda.",
            "Treino intenso e repetitivo pode trincar o osso aos poucos, sem uma pancada única.",
            "É a fratura por estresse.",
            "O sinal: dor que piora com a atividade e melhora no repouso.",
            "Dor sempre no mesmo ponto, a cada treino, merece avaliação.",
            "Dor é aviso, não troféu.",
            "Aumentar o treino aos poucos e respeitar o descanso previne boa parte dessas fraturas.",
            "Manda pra quem acha que osso só quebra em queda.",
        ],
        "cta": "Manda pra quem acha que osso só quebra em queda.",
        "legenda": (
            "Nem toda fratura de quem treina vem de uma queda. Na fratura por estresse, treino intenso e "
            "repetitivo pode trincar o osso aos poucos, sem um trauma único, com dor que piora com a "
            "atividade e melhora no repouso. Dor localizada que reaparece a cada treino, mesmo sem “a” "
            "pancada, merece avaliação, e a dor que persiste mesmo parando o treino por dias também. Dor é "
            "aviso, não troféu: dor que persiste ou limita o esporte deve ser avaliada na ortopedia "
            "pediátrica, não é normal. Aumentar o treino aos poucos e respeitar o descanso previne boa parte "
            "dessas fraturas no jovem atleta."
        ),
    },
    {
        "id": "cf_joelho_quadril",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_joelho_quadril",
        "gancho": ["DÓI O JOELHO.", "E É O QUADRIL?"],
        "tela": [
            "JOELHO",
            "?",
            "AVISA",
            "QUADRIL",
            "NA CRIANÇA",
            "COXA",
            "DOR NO JOELHO",
            "SEM MOTIVO?",
            "TAMBÉM SE OLHA O QUADRIL",
            "PRÉ-ADOLESCENTE",
            "VIRILHA",
            "MANCANDO",
            "SEM TRAUMA CLARO",
            "AVALIAÇÃO",
            "SEM DEMORA",
            "EXAME CLÍNICO",
            "QUANDO INDICADO",
            "RADIOGRAFIA",
            "AVALIAR CEDO",
        ],
        "roteiro": [
            "Dor no joelho? Às vezes, quem está avisando é o quadril.",
            "Na criança, dói no joelho ou na coxa, mas pode vir do quadril.",
            "Dor no joelho sem motivo? Também se olha o quadril.",
            "No pré-adolescente, dor na virilha, coxa ou joelho, mancando, sem trauma claro?",
            "Merece avaliação sem demora.",
            "O exame clínico e, quando indicado, a radiografia ajudam a esclarecer.",
            "Avaliar cedo faz diferença.",
            "Manda pra quem acha que dor no joelho vem sempre do joelho.",
        ],
        "cta": "Manda pra quem acha que dor no joelho vem sempre do joelho.",
        "legenda": (
            "O quadril às vezes “avisa” doendo no joelho ou na coxa: na criança, dor no joelho ou na coxa, "
            "com mancar e sem trauma claro, pode ter origem no quadril. Por isso, diante de dor no joelho "
            "sem motivo, também se olha o quadril. No pré-adolescente, dor no quadril, na virilha, na coxa "
            "ou no joelho com claudicação (o mancar) e sem trauma claro merece avaliação sem demora na "
            "ortopedia pediátrica. O exame clínico e, quando indicado, a radiografia ajudam a esclarecer, e "
            "a avaliação precoce faz diferença. Mancar que aparece sem queda nem pancada, ou que dura mais "
            "de um dia, merece atenção. Com febre e manqueira juntas, procure atendimento no mesmo dia."
        ),
    },
    {
        "id": "cf_andador",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "familia": "pediatria",
        "cena": "cf_andador",
        "gancho": ["ANDADOR ENSINA", "A ANDAR?"],
        "tela": [
            "NÃO ENSINA",
            "PARECE QUE AJUDA",
            "SÓ DESLIZA",
            "PONTA DOS PÉS",
            "EQUILÍBRIO",
            "CAINDO",
            "LEVANTANDO",
            "FIRMANDO",
            "O PRÓPRIO PESO",
            "NÃO ANTECIPA O ANDAR",
            "USADO EM EXCESSO",
            "QUEDAS",
            "O QUE AJUDA",
            "CHÃO LIVRE",
            "DESCALÇO",
            "TEMPO",
            "EMPURRADOR",
            "quando o bebê já fica de pé sozinho",
        ],
        "roteiro": [
            "O andador não ensina o bebê a andar.",
            "Parece que ajuda: a criança se move.",
            "Mas ali ela só desliza, empurrando com a ponta dos pés.",
            "Andar é equilíbrio. Equilíbrio se aprende caindo, levantando e firmando o próprio peso.",
            "O andador não antecipa o andar. Usado em excesso, está associado a quedas.",
            "O que ajuda: chão livre, descalço e tempo.",
            "O empurrador entra quando o bebê já fica de pé sozinho.",
            "Manda pra quem tá esperando o primeiro passo.",
        ],
        "cta": "Manda pra quem tá esperando o primeiro passo.",
        "legenda": (
            "O andador não ensina o bebê a andar: parece que ajuda porque a criança se move, mas ali ela só "
            "desliza, empurrando com a ponta dos pés. Andar é equilíbrio, e equilíbrio se aprende caindo, "
            "levantando e firmando o próprio peso. O andador não antecipa o andar e, usado em excesso, está "
            "associado a quedas e muda o apoio do quadril enquanto ele se forma; sociedades de pediatria "
            "desaconselham o uso. O que fortalece de verdade é engatinhar e explorar o chão com segurança, "
            "no tempo da criança: chão livre, descalço e tempo. O empurrador entra quando o bebê já fica de "
            "pé sozinho."
            "\n\n"
            "Não andar até por volta dos 18 meses, ou perder uma habilidade já conquistada, merece avaliação "
            "na ortopedia pediátrica."
        ),
    },
    # ------------------------------------------------------------ FORMATOS NOVOS — 26/10/2026 (vagas de ter/qui/sáb)
    # Rafael, 24/10: "uma peça parecida como o como funciona, para a gente colocar no lugar desse carrossel [...]
    # entretenimento. Que prende a atenção"; aprovou os 4 formatos ("colocar eles, os quatro formatos [...] um cada
    # dia [...] intercalar um formato novo com como funciona") e, vendo os pilotos, "conferido, segue" (26/10).
    # Séries: Qual dos dois (qual_dos_dois), Mito na prova (mito_na_prova), Câmera lenta (camera_lenta) e Chama o VAR
    # (chama_o_var). Processo: 4 conceitos + crítica; pilotos com 2 rodadas de leitor às cegas; 8 episódios com
    # roteirista + verificador, cena, revisor adversarial, leitor às cegas e correção; fatos SÓ de fonte publicada ou
    # aprovada (253 trechos conferidos mecanicamente). Temas pela regra de 14 dias (Rafael, 24/10).
    {
        "id": "cf_chamaovar_rotina_fixador",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "rotina_fixador",
        "familia": "reconstrucao",
        "cena": "cf_chamaovar_rotina_fixador",
        "gancho": ["O FIXADOR PARECE", "UMA ALÇA. PODE?"],
        "tela": [
            "VAR",
            "FIXADOR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "CHECANDO",
            "ANULADO",
            "VALIDADO",
            "JEITO CERTO",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Segurar no fixador pra levantar: pode?",
            "Anulado: o fixador não é alça. Mão na cadeira, e sobe pela perna livre.",
            "Cadeira baixa e fofinha: pode?",
            "Anulado: baixa e macia demais, força o joelho e o fixador.",
            "Cobrir o fixador com capa: pode?",
            "Validado: não enrosca no lençol, e protege quem dorme ao lado.",
            "No seu caso, quem apita é a sua equipe.",
            "Manda pra quem ia errar o lance da cadeira.",
        ],
        "cta": "Manda pra quem ia errar o lance da cadeira.",
        "legenda": (
            "Chama o VAR: com fixador externo, pode ou não pode? Segurar no fixador para levantar: não pode. "
            "O fixador não é alça: use-o para apoiar a perna só do jeito que a sua equipe mostrou. Apoie as "
            "mãos nos braços da cadeira e suba pela perna que está livre. Cadeira baixa ou macia demais: não "
            "pode. Ela obriga a forçar o joelho e o aparelho; a cadeira certa é firme, com braços e não "
            "muito baixa. Capa de tecido sobre o aparelho: pode. Ela não enrosca no lençol e protege quem "
            "dorme ao lado. Cada fase do tratamento pode ter uma orientação diferente: no seu caso, quem "
            "decide é a sua equipe. Dor forte e nova ao acordar: avise a equipe."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_ponta_pes",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "ponta_pes",
        "familia": "pediatria",
        "cena": "cf_cameralenta_ponta_pes",
        "gancho": ["FILHO NA PONTINHA:", "NORMAL ATÉ QUANDO?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "3 ANOS",
        ],
        "roteiro": [
            "Filho na pontinha: normal até quando? Volta. Câmera lenta.",
            "Pousa pela ponta, e o calcanhar não desce.",
            "Nos primeiros anos, é comum e costuma passar sozinho.",
            "Mas a idade importa.",
            "Depois dos três anos, ainda na ponta o tempo todo? Vale uma avaliação.",
            "Fica de olho também: é só de um lado? A panturrilha fica durinha? Demorou pra andar?",
            "Esses sinais pedem atenção.",
            "Manda pra quem vê o filho na pontinha o dia inteiro.",
        ],
        "cta": "Manda pra quem vê o filho na pontinha o dia inteiro.",
        "legenda": (
            "Andar na ponta dos pés: normal até quando? Na câmera lenta aparece o detalhe: o pé pousa pela "
            "ponta, e o calcanhar não desce. Nos primeiros anos, é comum e costuma passar sozinho: muita "
            "criança experimenta a ponta do pé e larga sem ninguém pedir. A regra prática é a dos 3 anos: se "
            "depois dessa idade a criança ainda anda na ponta o tempo todo, vale uma avaliação."
            "\n\n"
            "Fique de olho também se é só de um lado, se a panturrilha fica durinha ou se veio junto com uma "
            "demora para começar a andar: esses sinais pedem atenção. As causas vão de um hábito da "
            "infância, que desaparece sozinho, a um encurtamento real na panturrilha, ou outras que merecem "
            "investigação: a avaliação ortopédica define a causa. A câmera lenta, o avanço rápido e a luz "
            "sob o calcanhar só ilustram a regra, e o elástico é só uma comparação com a panturrilha "
            "durinha: não é exame, nem teste para fazer em casa, nem aparelho."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_qualdosdois_pe_chato",
        "formato": "qual_dos_dois",
        "serie": "Qual dos dois",
        "tema": "pe_chato",
        "familia": "pediatria",
        "cena": "cf_qualdosdois_pe_chato",
        "gancho": ["PÉ DE BEBÊ:", "CHATO OU COM ARCO?"],
        "tela": [
            "QUAL DOS DOIS?",
            "2 RODADAS",
            "RODADA 1",
            "RODADA 2",
            "BÔNUS",
            "A",
            "B",
            "2",
            "1",
        ],
        "roteiro": [
            "Pé de bebê: chato ou com arco? Chuta: A? Ou B?",
            "A, o pé chato! Todo bebê tem. E o arco? Se forma sozinho, ao longo da infância.",
            "Agora, mais difícil: qual dos dois merece avaliação? A? Ou B?",
            "B! Um pé é diferente do outro: isso merece avaliação.",
            "Bônus: o pé que dói também merece.",
            "Manda pra quem fica preocupado com pé chato!",
        ],
        "cta": "Manda pra quem fica preocupado com pé chato!",
        "legenda": (
            "Qual dos dois? Todo bebê nasce com o pé chato (pé plano), e o arco se forma sozinho ao longo da "
            "infância, conforme a criança anda e corre. O pé plano flexível é comum na infância, e a "
            "palmilha não molda esse arco. O que merece avaliação na ortopedia pediátrica é o pé que dói ou "
            "cansa, o pé rígido e o pé que ficou chato só de um lado: um pé diferente do outro. No vídeo, a "
            "tinta azul marca só a parte da sola que encosta no chão: é um desenho para ilustrar a "
            "diferença, não é exame nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_mitonaprova_pinos",
        "formato": "mito_na_prova",
        "serie": "Mito na prova",
        "tema": "pinos",
        "familia": "reconstrucao",
        "cena": "cf_mitonaprova_pinos",
        "gancho": ["GAZE LIMPA", "PODE SUJAR?"],
        "tela": [
            "FIXADOR",
            "MITO OU VERDADE?",
            "TESTE",
            "UMA GAZE SÓ",
            "UMA GAZE POR PINO",
            "1",
            "2",
            "3",
            "MITO",
            "VERDADE",
            "PEGOU CARONA",
            "SINAIS DE INFECÇÃO",
            "PUS",
            "MAU CHEIRO",
            "VERMELHIDÃO",
            "QUE CRESCE",
            "DOR NOVA",
            "AVISE A EQUIPE",
            "FEBRE: PRONTO-SOCORRO",
        ],
        "roteiro": [
            "Gaze limpa, fixador na perna, três pinos. Vamos pôr à prova.",
            "No pino um, tinta invisível, a sujeira de mentira.",
            "De um lado, uma gaze para os três.",
            "Do outro, uma gaze por pino.",
            "Parece limpo? Luz negra.",
            "Veredito: verdade. A sujeira pegou carona na gaze.",
            "Um material para cada pino.",
            "Sinais de infecção: pus, mau cheiro, vermelhidão que cresce, dor nova. Avise a equipe. Com febre, pronto-socorro.",
            "Manda pra quem cuida de um fixador.",
        ],
        "cta": "Manda pra quem cuida de um fixador.",
        "legenda": (
            "Mito na prova: gaze limpa pode sujar? No pino do fixador externo, é verdade, se ela já passou "
            "por outro pino. A higiene diária dos trajetos dos pinos é parte do tratamento, e a rotina é a "
            "que a sua equipe ensinou. Uma regra vale para todo mundo: mãos lavadas e um material para cada "
            "pino, nunca a mesma gaze de um pino para o outro — é assim que uma infecção pula de um ponto "
            "para o outro. A tinta invisível e a luz negra do vídeo são só uma demonstração da regra, não um "
            "teste para fazer em casa: no pino, use apenas o que a equipe orientou, sem pomada ou produto "
            "por conta própria. Reação leve na pele ao redor do pino é comum. Sinais de infecção — secreção "
            "com pus ou mau cheiro, vermelhidão que aumenta ou dor nova — pedem contato precoce com a "
            "equipe; com febre, pronto-socorro."
            "\n\n"
            "Narração com voz digital (IA).\nDr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE "
            "137901"
        ),
    },
    {
        "id": "cf_var_primeiros_socorros",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "socorros",
        "familia": "pediatria",
        "cena": "cf_var_primeiros_socorros",
        "gancho": ["TORCEU O PÉ:", "CORRE QUE PASSA?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "CHECANDO",
            "ANULADO",
            "VALIDADO",
            "JEITO CERTO",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Torceu o pé: corre que passa?",
            "Anulado: dor que faz parar tira do jogo. Não pisa pra testar.",
            "Massagem forte pra desinchar: pode?",
            "Anulado: logo depois da torção, massagem forte aumenta o inchaço. Gelo com pano e pé pra cima.",
            "Caiu e o braço ficou torto. Imobilizar como está: pode?",
            "Validado: não puxa nem endireita, e vai pro pronto-socorro.",
            "Na dúvida, quem apita é o médico.",
            "Manda pra quem ia errar o lance da massagem.",
        ],
        "cta": "Manda pra quem ia errar o lance da massagem.",
        "legenda": (
            "Chama o VAR: primeiros socorros no jogo, pode ou não pode? Torceu o pé e “corre que passa”: não "
            "pode. Dor que faz parar não se “corre para passar”: tire do jogo, tire o tênis com cuidado, "
            "eleve o pé e não force o apoio para “testar”. Massagem forte logo depois da torção: não pode, "
            "porque aumenta o inchaço. Nas primeiras 48 horas, é gelo com pano por 15 minutos, com o pé "
            "elevado. Calor é para tensão muscular crônica, não para a lesão recente. Caiu e o braço ficou "
            "torto: imobilizar como está, pode. Nunca puxe nem endireite o membro: apoie com algo rígido e "
            "macio, sem apertar, junto ao corpo numa tipoia improvisada, mantenha a criança calma e vá ao "
            "pronto-socorro. Deformidade visível, dormência, mão ou pé muito pálido ou frio: emergência. Não "
            "conseguir pisar ou usar o braço, com dor importante, pede avaliação no mesmo dia. Os lances do "
            "vídeo só ilustram os primeiros minutos: na dúvida, avalie."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_joelho_estala",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "joelho",
        "familia": "pediatria",
        "cena": "cf_cameralenta_joelho_estala",
        "gancho": ["JOELHO FEZ “CREC”?", "SÓ SOM OU ALERTA?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "SÓ SOM",
        ],
        "roteiro": [
            "Joelho do filho fez crec? Volta. Câmera lenta.",
            "Só som ou alerta? Repara no que vem junto.",
            "Estalou, esticou inteirinho e seguiu pulando.",
            "Sem dor e sem inchaço, é só som.",
            "Costuma ser tendão deslizando, ou bolha de gás na articulação. Coisa normal do corpo.",
            "Agora, atenção: o estalo vem com dor? O joelho incha? Trava e não estica?",
            "Aí sim, procure avaliação.",
            "Manda pra quem se assusta com o joelho que estala.",
        ],
        "cta": "Manda pra quem se assusta com o joelho que estala.",
        "legenda": (
            "Joelho que faz crec: só som ou alerta? Estalo no joelho da criança, sem dor, é quase sempre "
            "inofensivo, mesmo assustando os pais. O barulho costuma ser tendão deslizando sobre o osso ou "
            "bolhas de gás dentro da articulação: fenômenos normais do corpo. O que tranquiliza é o "
            "conjunto: se a criança corre, pula e brinca sem reclamar e sem inchaço, é só som."
            "\n\n"
            "Acenda o alerta quando o estalo vem acompanhado de dor, inchaço, travamento (o joelho que "
            "“trava” e não estende direito) ou sensação de falseio. Joelho que incha, trava ou falseia pede "
            "avaliação sem demora na ortopedia pediátrica. O sintoma guia, não o barulho. A câmera lenta do "
            "vídeo só ilustra o que olhar junto com o estalo: não é exame nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_qualdosdois2_dor_crescimento",
        "formato": "qual_dos_dois",
        "serie": "Qual dos dois",
        "tema": "dor_crescimento",
        "familia": "pediatria",
        "cena": "cf_qualdosdois2_dor_crescimento",
        "gancho": ["DOR NA PERNA À NOITE:", "LEVO OU ESPERO?"],
        "tela": [
            "QUAL DOS DOIS?",
            "A",
            "B",
            "0,25×",
            "NA DÚVIDA, AVALIE.",
            "NA DÚVIDA,",
            "AVALIE.",
            "MANCOU COM FEBRE?",
            "PROCURE ATENDIMENTO NO MESMO DIA.",
            "PROCURE ATENDIMENTO",
            "NO MESMO DIA.",
        ],
        "roteiro": [
            "Dor na perna à noite: levo ou espero?",
            "A manhã seguinte dá a pista.",
            "Mesma noite, duas manhãs.",
            "Qual merece avaliação? A? Ou B?",
            "A! Olha o passo: mancou de manhã.",
            "Não espera, avalia.",
            "E o B? Sumiu de manhã, brinca normal.",
            "Nas duas pernas, à noite, sem inchaço e sem febre: padrão da dor de crescimento.",
            "Na dúvida, avalie.",
            "Mancou com febre? Procure atendimento no mesmo dia.",
            "Manda pra quem já perdeu o sono com essa dor.",
        ],
        "cta": "Manda pra quem já perdeu o sono com essa dor.",
        "legenda": (
            "Qual dos dois? Mesma noite, duas manhãs. Dor de crescimento existe, é comum na infância e não é frescura. O padrão que tranquiliza: dói nas duas pernas, no fim do dia ou à noite, sem inchaço e sem febre, e some pela manhã, com a criança brincando normal no dia seguinte. Se a dor é só de um lado, com inchaço, febre ou faz mancar de manhã, não trate como “crescimento”: avalie. Fogem desse padrão e merecem avaliação na ortopedia pediátrica: dor sempre no mesmo ponto; inchaço, calor ou febre junto; e dor que invade o dia, fazendo mancar, limitar o brincar ou acordar sempre. Na dúvida, avalie."
            "\n\n"
            "Criança mancando: na ortopedia pediátrica, sempre se avalia. Com febre e manqueira juntas, procure atendimento no mesmo dia. Não há exame que “prove”. O médico reconhece pelo padrão típico e descarta o que precisa de atenção. A câmera lenta e o círculo do vídeo só ilustram o passo da criança: não é exame nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_mito_mochila_coluna",
        "formato": "mito_na_prova",
        "serie": "Mito na prova",
        "tema": "escoliose",
        "familia": "pediatria",
        "cena": "cf_mito_mochila_coluna",
        "gancho": ["MOCHILA PESADA", "ENTORTA A COLUNA?"],
        "tela": [
            "MITO OU VERDADE?",
            "TESTE",
            "MOCHILA LEVE",
            "MITO",
            "VERDADE",
            "ATÉ 10 A 15%",
            "DO PESO DA CRIANÇA",
            "ESCOLIOSE",
            "COSTUMA NÃO DOER",
            "NO COMEÇO",
            "OMBRO MAIS ALTO",
            "CINTURA ASSIMÉTRICA",
            "LEVE PARA AVALIAÇÃO",
        ],
        "roteiro": [
            "Todo dia, uma mochila assim. Vamos pôr à prova.",
            "Do outro lado, mochila leve.",
            "Peso exagerado: dor nas costas e ombros, e postura ruim enquanto carrega.",
            "Agora, tira a mochila: a postura volta.",
            "Veredito: mito. Pode doer, mas causar escoliose? Não há prova.",
            "Mochila cheia: até dez a quinze por cento, do peso da criança.",
            "E a escoliose? Costuma não doer no começo.",
            "Ombro mais alto, cintura assimétrica? Leve para avaliação.",
            "Manda pra quem arruma a mochila do filho.",
        ],
        "cta": "Manda pra quem arruma a mochila do filho.",
        "legenda": (
            "Mito na prova: mochila pesada entorta a coluna? Pode doer, sim: o peso excessivo causa dor nas "
            "costas e ombros e má postura na hora de carregar, um desconforto real. Mas não há prova de que "
            "mochila cause escoliose ou deformidade permanente. A regra prática: a mochila cheia não deveria "
            "passar de 10 a 15% do peso da criança; use as duas alças, ajustada ao corpo, e leve só o "
            "essencial. Já a escoliose costuma não doer no começo, por isso o sinal é visual: um ombro mais "
            "alto que o outro, a cintura assimétrica, uma escápula mais saliente. Viu? Leve para avaliação "
            "na ortopedia pediátrica. E dor nas costas persistente na criança merece atenção: dor que acorda "
            "à noite, febre, perda de peso ou dor que piora e limita as atividades pedem avaliação. O teste "
            "do vídeo é só uma ilustração da regra."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_var_gesso",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "gesso_placa",
        "familia": "pediatria",
        "cena": "cf_var_gesso",
        "gancho": ["COCEIRA NO GESSO?", "SECADOR PODE?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "CHECANDO",
            "VALIDADO",
            "SÓ AR FRIO",
            "ANULADO",
            "JEITO CERTO",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Coceira no gesso? Secador: pode?",
            "Validado: ar frio alivia a coceira. Quente, nunca.",
            "E a régua pra coçar: pode?",
            "Anulado: arranhão lá dentro pode infeccionar.",
            "Gesso no chuveiro: pode?",
            "Anulado: molhado, ele perde a função e machuca a pele. Capa impermeável.",
            "No seu caso, quem apita é a sua equipe.",
            "Manda pra quem tem criança engessada em casa.",
        ],
        "cta": "Manda pra quem tem criança engessada em casa.",
        "legenda": (
            "Chama o VAR: com gesso, pode ou não pode? Secador para a coceira: pode. Ar frio de secador "
            "(nunca quente) alivia a coceira. Régua ou qualquer objeto para coçar: não pode. Não introduza "
            "objetos dentro do gesso: arranhões escondidos podem infeccionar. Gesso no chuveiro: não pode. O "
            "gesso comum não é feito para molhar: molhado, ele perde a função e machuca a pele. No banho, "
            "capa impermeável, sem mergulhar o gesso; a equipe orienta como proteger. E manter o membro "
            "elevado nos primeiros dias reduz o inchaço. No seu caso, siga a orientação da equipe. Dedos "
            "roxos, pálidos ou frios, formigamento, inchaço forte, dor que cresce apesar do remédio, ou a "
            "criança muito agitada e chorando sem parar: isso não espera. Pronto-socorro na hora, avisando a "
            "equipe no caminho."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_qualdosdois_pino",
        "formato": "qual_dos_dois",
        "serie": "Qual dos dois",
        "tema": "pinos",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_qualdosdois_pino",
        "gancho": ["VERMELHO NO PINO:", "QUAL É O COMUM?"],
        "tela": [
            "QUAL DOS DOIS?",
            "2 RODADAS",
            "RODADA 1",
            "RODADA 2",
            "BÔNUS",
            "POUCA SECREÇÃO CLARA",
            "DOR QUE CRESCE",
            "A",
            "B",
            "2",
            "1",
        ],
        "roteiro": [
            "Vermelho no pino: qual é o comum? Chuta: A? Ou B?",
            "A! Reação leve na pele é comum.",
            "Vermelhidão que cresce, como na B: pronto-socorro na hora.",
            "Agora, mais difícil: qual pede pronto-socorro? A? Ou B?",
            "B! Dor que cresce no pino: pronto-socorro. Pouca secreção clara é comum.",
            "Bônus: pus, mau cheiro ou febre? Pronto-socorro na hora. Um sinal só já basta.",
            "Manda pra quem cuida dos pinos todo dia!",
        ],
        "cta": "Manda pra quem cuida dos pinos todo dia!",
        "legenda": (
            "Qual dos dois? No pino do fixador externo, uma reação leve na pele ao redor do pino, "
            "com pouca vermelhidão ou secreção clara, é comum e nem sempre indica problema. O que "
            "muda a leitura é a evolução: o que piora, cresce ou passa a doer mais.\n\nVermelhidão "
            "que aumenta, calor, dor crescente ou secreção diferente do habitual? Vá ao "
            "pronto-socorro na hora. Um sinal só já basta. Febre também conta.\n\nNada de "
            "antibiótico ou pomada por conta própria: quem decide é a equipe que acompanha o caso. "
            "Vale para todo mundo que está com o aparelho, na reconstrução de um osso ou no "
            "tratamento de uma discrepância de membros. Os pinos do vídeo são desenhos para "
            "ilustrar a diferença, não são fotos de paciente.\n\nDr. Rafael Vargas · Médico "
            "ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_osso_crianca",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "fratura_crianca",
        "familia": "pediatria",
        "cena": "cf_cameralenta_osso_crianca",
        "gancho": ["CAIU E LEVANTOU:", "ENTÃO NÃO QUEBROU?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "GALHO VERDE",
        ],
        "roteiro": [
            "Caiu e levantou? Volta. Câmera lenta.",
            "Então não quebrou? Repara: a mão chegou primeiro.",
            "Queda com a mão espalmada é causa comum de fratura no cotovelo e no punho.",
            "Criança tem fraturas próprias, como em galho verde.",
            "Nem toda fratura incha ou fica roxa na hora.",
            "Protege o braço? Não pega as coisas? Dói num ponto do osso?",
            "Viu um desses? Apoie o braço junto ao corpo. Leve pra avaliar.",
            "Manda pra quem acha que, se levantou, não quebrou.",
        ],
        "cta": "Manda pra quem acha que, se levantou, não quebrou.",
        "legenda": (
            "Caiu e levantou: então não quebrou? A maioria das quedas da própria altura assusta mais que "
            "machuca, e observar costuma bastar. Mas como caiu importa: queda com a mão espalmada é causa "
            "comum de fratura no cotovelo e no punho. E a criança tem fraturas próprias, como a “em galho "
            "verde”, que podem não ser óbvias e precisam de avaliação. Nem toda fratura incha ou fica roxa "
            "na hora: a dor que não passa é o que mais importa."
            "\n\n"
            "Fique de olho se a criança protege o braço, não pega as coisas como antes ou sente dor num "
            "ponto do osso (não no músculo). Não tente esticar nem “testar” o braço: apoie junto ao corpo, "
            "numa tipoia improvisada, ponha gelo com pano por cima, sem apertar, e procure avaliação. "
            "Deformidade, muito inchaço, dormência ou mão pálida ou fria: pronto-socorro sem demora. A "
            "câmera lenta, a lupa e o galhinho do vídeo são ilustrações esquemáticas do que olhar: não são "
            "exame nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_mito_estalar_joelho",
        "formato": "mito_na_prova",
        "serie": "Mito na prova",
        "tema": "joelho",
        "familia": "pediatria",
        "cena": "cf_mito_estalar_joelho",
        "gancho": ["JOELHO DO FILHO", "ESTALANDO FAZ MAL?"],
        "tela": [
            "TESTE",
            "MITO OU VERDADE?",
            "ESTALA",
            "NÃO ESTALA",
            "MITO",
            "VERDADE",
            "SEM DOR",
            "O SINTOMA GUIA",
            "NÃO O BARULHO",
            "O QUE LIGA O ALERTA",
            "DÓI",
            "INCHA",
            "TRAVA",
            "FALSEIA",
            "MERECE AVALIAÇÃO",
        ],
        "roteiro": [
            "Agachou, e o joelho fez crec. Vamos pôr à prova.",
            "Do outro lado, um joelho que não estala.",
            "Agacha de novo: crec, crec, crec.",
            "Agora, os dois correm e pulam.",
            "Veredito: mito. Estalo no joelho, sem dor, é quase sempre inofensivo.",
            "O sintoma guia, não o barulho.",
            "Mas se o joelho dói, incha, trava ou falseia: merece avaliação.",
            "Manda pra quem se assusta com o estalo do filho.",
        ],
        "cta": "Manda pra quem se assusta com o estalo do filho.",
        "legenda": (
            "Mito na prova: o joelho do filho estalando faz mal? A ideia de que todo estalo (a tal "
            "crepitação) é sinal de desgaste é mito: estalo no joelho da criança, sem dor, é quase sempre "
            "inofensivo, mesmo assustando os pais. O barulho costuma ser tendão deslizando sobre o osso ou "
            "bolhas de gás dentro da articulação, fenômenos normais. Articulações que estalam sem dor, "
            "inchaço ou travamento costumam ser benignas, e estalo sem dor não é motivo para parar de se "
            "mexer: movimento é aliado. O estalo acompanhado de dor, inchaço, travamento ou falseio é que "
            "merece avaliação — na criança, na ortopedia pediátrica. Joelho que incha, que trava e não "
            "estende direito, ou que falseia (dá a sensação de sair do lugar) pede avaliação sem demora. O "
            "sintoma guia, não o barulho. O teste do vídeo é só uma ilustração: não é exame nem teste para "
            "fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    # ------------------------------------------------------------ RODADA DO MOTOR — 31/10/2026 (vagas de ter/qui/sáb)
    # Rafael, 31/10, vendo os números (câmera lenta 25.612 de alcance em 1,8 dia; Chama o VAR 3.461 e 22,8 s
    # assistidos): "a gente vai investir nesses formatos novos"; "pode implementar" (rodízio câmera 2 : VAR 1) e
    # "pode rodar o motor agora". 5 câmera lenta + 3 Chama o VAR: pauta pela regra de temas (7 dias), roteirista +
    # verificador, cena, revisor adversarial, leitor às cegas, correção e 2ª leitura às cegas no mp4 FINAL
    # (calibrada em 5 peças publicadas); fatos SÓ de fonte publicada ou aprovada (conferência mecânica, 0 sem lastro).
    {
        "id": "cf_cameralenta_pe_pra_dentro",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "pe_virado",
        "familia": "pediatria",
        "cena": "cf_cameralenta_pe_pra_dentro",
        "gancho": ["TROPEÇA NO", "PRÓPRIO PÉ?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "PÉ",
            "CANELA",
            "COXA",
            "SÓ DE UM LADO",
            "DOR",
            "QUEDAS DEMAIS",
            "PIORA",
        ],
        "roteiro": [
            "Tropeça no próprio pé? Volta. Câmera lenta.",
            "Repara: a ponta do pé virou pra dentro e esbarrou no outro.",
            "Andar de pombinho.",
            "Pode ser um leve giro no pé, na canela ou até na coxa.",
            "A regra é o tempo: a rotação costuma se ajustar sozinha.",
            "O alerta: só de um lado? Dor? Quedas demais? Piora?",
            "Aí vale o ortopedista olhar. Filmar ajuda na consulta, mas não dá diagnóstico.",
            "Manda pra quem vê o filho tropeçar no próprio pé.",
        ],
        "cta": "Manda pra quem vê o filho tropeçar no próprio pé.",
        "legenda": (
            "Tropeça no próprio pé? Na câmera lenta aparece o detalhe: a ponta do pé vira para dentro e, "
            "nesse passo, esbarra no outro. É o andar de pombinho, o pé virado para dentro ao andar. Pode "
            "vir de uma leve torção (um giro) do pé, da canela ou do osso da coxa, todas variações comuns do "
            "crescimento, bem conhecidas da ortopedia pediátrica. A regra é o tempo: conforme a criança "
            "cresce, a rotação costuma se ajustar sozinha. Calçados especiais e órteses, na maioria dos "
            "casos, não mudam a evolução."
            "\n\n"
            "Nos primeiros anos, uma boa quantidade de quedas, sem mais nada, costuma ser normal. O alerta é "
            "quando ocorre só de um lado, dói, causa quedas demais, ou piora em vez de melhorar. Aí vale o "
            "ortopedista olhar. Para a consulta, vídeos curtos do andar, de frente e de costas, ajudam: o "
            "celular mostra o que a criança nem sempre repete no consultório. Mas o vídeo não dá "
            "diagnóstico: a câmera lenta não mostra se o giro vem do pé, da canela ou da coxa, e é o exame "
            "físico cuidadoso que orienta o diagnóstico. A câmera lenta, os anéis dourados e as pegadas do "
            "vídeo são ilustrações esquemáticas do que olhar: não são exame."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_var_pe_chato",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "pe_chato",
        "familia": "pediatria",
        "cena": "cf_var_pe_chato",
        "gancho": ["TÊNIS CARO CORRIGE", "PÉ CHATO DO FILHO?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "CHECANDO",
            "ANULADO",
            "NÃO MOLDA O ARCO",
            "VALIDADO",
            "JEITO CERTO",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Tênis caro pra corrigir pé chato: pode?",
            "Anulado: tênis não molda o pé. Só protege.",
            "Palmilha pra formar o arco: pode?",
            "Anulado: a palmilha não molda o arco. Na criança, flexível e sem dor, costuma melhorar sozinho.",
            "Descalço em casa, em piso seguro: pode?",
            "Validado: não custa nada e fortalece o pé.",
            "Pé que dói, durinho ou chato só de um lado? Aí quem apita é o ortopedista.",
            "Manda pra quem ia gastar achando que corrige.",
        ],
        "cta": "Manda pra quem ia gastar achando que corrige.",
        "legenda": (
            "Chama o VAR: pé chato na criança, pode ou não pode? Tênis caro para corrigir o pé chato: não "
            "pode. Tênis caro não molda nem corrige o pé da criança. O arco e a musculatura se desenvolvem "
            "com o movimento — andando, correndo, sentindo o chão — não com um solado especial. O papel do "
            "calçado é proteger: flexível, leve e no tamanho certo já basta. Palmilha para formar o arco: "
            "não pode. Todo bebê nasce com o pé plano e o arco se forma sozinho ao longo da infância — e a "
            "palmilha não molda esse arco. Em pé flexível e sem dor, ela costuma ser gasto desnecessário. "
            "Isso não quer dizer que a palmilha nunca tenha indicação: a indicação depende do exame, não só "
            "da aparência do pé. Descalço em casa, em piso seguro: pode. A dica que de fato ajuda não custa "
            "nada: tempo descalço em casa, em piso seguro, estimula o pé de verdade. O que merece avaliação "
            "é o pé que dói, que é rígido ou que ficou chato só de um lado: aí vale passar com o "
            "ortopedista."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_quadril_bebe",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "quadril_bebe",
        "familia": "pediatria",
        "cena": "cf_cameralenta_quadril_bebe",
        "gancho": ["UM LADO ABRE MENOS", "NA HORA DA FRALDA?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "UM LADO ABRE MENOS",
        ],
        "roteiro": [
            "Um lado abre menos? Volta. Câmera lenta.",
            "Repara: essa perninha para no meio do caminho.",
            "Na troca de fralda, com pressa, passa batido.",
            "Pode ser sinal de displasia do quadril: o quadril que não encaixa.",
            "O teste do pezinho não detecta.",
            "A avaliação é clínica e, às vezes, com ultrassom.",
            "Identificado nos primeiros meses, o tratamento costuma ser mais simples.",
            "Na dúvida, leve ao ortopedista pediátrico.",
            "Manda pra quem vive trocando fralda.",
        ],
        "cta": "Manda pra quem vive trocando fralda.",
        "legenda": (
            "Um lado abre menos na hora da fralda? Na câmera lenta aparece o detalhe: as duas perninhas "
            "abrem juntas, e uma para no meio do caminho. Com pressa, isso passa batido, mas é um sinal que "
            "pede um olhar com calma. Pode ser sinal de displasia do desenvolvimento do quadril, o quadril "
            "que não encaixa bem desde cedo. Quem avalia é o exame clínico do bebê, às vezes com ultrassom: "
            "a displasia não aparece no teste do pezinho."
            "\n\n"
            "Dobrinhas da coxa diferentes e uma perna parecendo mais curta também entram na lista do que "
            "observar. Identificado nos primeiros meses, o tratamento costuma ser mais simples. Na dúvida, "
            "leve ao ortopedista pediátrico. A câmera lenta, os leques dourados e a bolinha na conchinha só "
            "ilustram o que observar durante a troca: não é manobra, nem exame, nem teste para fazer em "
            "casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_cotovelo_baba",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "cotovelo_baba",
        "familia": "pediatria",
        "cena": "cf_cameralenta_cotovelo_baba",
        "gancho": ["UPA PELA MÃO", "E O BRAÇO PAROU?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "NA MÃO",
            "NO COTOVELO",
            "NÃO PUXE NEM FORCE",
            "PELAS AXILAS",
        ],
        "roteiro": [
            "Upa pela mão! Volta. Câmera lenta.",
            "E o braço parou? Repara: o puxão é na mão, mas é no cotovelo que um ligamento escorrega.",
            "Pousou: a criança deixa o braço esticado ao lado do corpo, e não quer mexer.",
            "É a pronação dolorosa, comum em crianças pequenas.",
            "Não puxe nem force.",
            "Leve pra avaliar: a correção pelo ortopedista costuma ser rápida.",
            "Pra ajudar a prevenir, upa pelas axilas. Não pelas mãos ou pulsos.",
            "Manda pra quem vive dizendo upa.",
        ],
        "cta": "Manda pra quem vive dizendo upa.",
        "legenda": (
            "Upa pela mão, e o braço parou? Na câmera lenta aparece o detalhe: o puxão é na mão, mas é no "
            "cotovelo que um ligamento “escorrega”. É a pronação dolorosa, o “cotovelo de babá”, comum em "
            "crianças pequenas, e o apelido não aponta culpado: acontece quando se puxa a criança pequena "
            "pela mão ou pelo braço, num gesto do dia a dia, como o upa para vencer um degrau ou uma poça. A "
            "criança chora, deixa o braço esticado ao lado do corpo e não quer mexer, sem inchaço aparente."
            "\n\n"
            "Não puxe nem force: não tente resolver puxando. A redução deve ser feita por quem sabe, após "
            "avaliar: a correção é com o ortopedista, e costuma ser rápida. Na hora do upa, prefira as "
            "axilas: levantar a criança pelas axilas, e não pelas mãos ou pulsos, ajuda a prevenir. Se a "
            "criança caiu sobre a mão ou o braço e há deformidade, muito inchaço, dormência ou mão "
            "pálida/fria: pronto-socorro sem demora. A câmera lenta e a lupa do vídeo são ilustrações "
            "esquemáticas: não são exame nem mostram como corrigir."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_var_dor_crescimento",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "dor_crescimento",
        "familia": "pediatria",
        "cena": "cf_var_dor_crescimento",
        "gancho": ["DOR DE CRESCIMENTO", "MASSAGEM PODE?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "CHECANDO",
            "VALIDADO",
            "SE DÓI NAS DUAS PERNAS",
            "ANULADO",
            "JEITO CERTO",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Dor nas pernas à noite: massagem, pode?",
            "Validado: massagem e compressa morna costumam aliviar. Fica perto: a criança sente a sua calma.",
            "E chamar de frescura: pode?",
            "Anulado: dor de crescimento é real, e some pela manhã.",
            "Dor de um lado só, inchaço, febre ou manqueira. Chamar de crescimento: pode?",
            "Anulado: não trate como crescimento. Leve para avaliar.",
            "Febre e manqueira juntas: atendimento no mesmo dia.",
            "Manda pra quem faz massagem na perninha à noite.",
        ],
        "cta": "Manda pra quem faz massagem na perninha à noite.",
        "legenda": (
            "Chama o VAR: crise de dor na perna à noite, pode ou não pode? Compressa morna e massagem na "
            "perna: pode. Costumam aliviar bem na hora. E ficar perto, conversar e tranquilizar ajuda — a "
            "criança sente a sua calma. Isso vale para a dor de crescimento, sem pancada. Se houve queda, "
            "batida ou torção, a conduta é outra: nas primeiras 48h de um trauma, é gelo; calor não é para a "
            "lesão recente. Chamar de frescura: não pode. É fácil duvidar, porque no dia seguinte a criança "
            "brinca normal, mas dor de crescimento é real — não é frescura: dói nas duas pernas, à noite ou "
            "no fim do dia, sem inchaço e sem febre, e some pela manhã. Chamar qualquer dor de "
            "“crescimento”: também não pode. O nome errado pode atrasar o diagnóstico do que é diferente. Se "
            "a dor é só de um lado, com inchaço, febre ou faz mancar de manhã, não trate como “crescimento”: "
            "avalie. O mesmo vale para a dor que invade o dia, fazendo mancar, limitar o brincar ou acordar "
            "sempre. Não há exame que “prove”. O médico reconhece pelo padrão típico e descarta o que "
            "precisa de atenção. Com febre e manqueira juntas, procure atendimento no mesmo dia. No vídeo, "
            "os risquinhos em volta das pernas só mostram onde dói, e os ícones só ilustram os sinais: é "
            "desenho, não é exame nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_perna_curta",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "discrepancia",
        "familia": "pediatria",
        "cena": "cf_cameralenta_perna_curta",
        "gancho": ["PERNA MAIS CURTA:", "NORMAL ATÉ ONDE?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "MANCA",
            "DESNÍVEL NO QUADRIL",
            "ELA AINDA CRESCE",
        ],
        "roteiro": [
            "Perna mais curta: normal até onde? Volta a fita. Câmera lenta.",
            "Repara: ela manca. E o quadril fica desnivelado.",
            "Diferença bem pequena? Quase toda criança tem, e não dá sintoma.",
            "Mancar, desnível no quadril ou diferença nítida pede avaliação.",
            "A diferença se mede com exame, não no olho.",
            "Ela ainda vai crescer: dá pra prever a diferença final. E planejar com calma, se precisar.",
            "Diferença que aumenta rápido? Procure avaliação.",
            "Manda pra quem notou uma perna mais curta no filho.",
        ],
        "cta": "Manda pra quem notou uma perna mais curta no filho.",
        "legenda": (
            "Perna mais curta que a outra: normal até onde? O nome disso é discrepância de membro, ou "
            "anisomelia. Na câmera lenta aparece o detalhe: ela manca, e o quadril fica desnivelado. Calma: "
            "uma diferença bem pequena quase toda criança tem, e não dá sintoma. Vale avaliar quando ela "
            "manca, quando há desnível no quadril ou a diferença é nítida."
            "\n\n"
            "A diferença se mede com exame, a escanometria, não no olho nem na fita métrica. Diferenças "
            "pequenas costumam ser conduzidas com palmilha de compensação e observação. E o trunfo da "
            "infância é o crescimento: como a criança ainda cresce, dá para prever a diferença no final e "
            "planejar com tempo, se preciso."
            "\n\n"
            "Mancar que apareceu ou piorou, dor no quadril ou na coluna, ou diferença que aumenta rápido na "
            "criança: procure avaliação. A câmera lenta, as marcas douradas, o olho e o calendário do vídeo "
            "só ilustram os sinais: não são exame, nem medida, nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_escoliose",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "escoliose",
        "familia": "pediatria",
        "cena": "cf_cameralenta_escoliose",
        "gancho": ["TRONCO À FRENTE:", "OLHA AS COSTAS."],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "UM LADO MAIS ALTO",
            "COSTUMA NÃO DOER",
            "SINAL",
            "NÃO DIAGNÓSTICO",
            "NO ESTIRÃO",
        ],
        "roteiro": [
            "Tronco à frente: olha as costas, por trás. De novo, em câmera lenta.",
            "Repara: um lado fica mais alto.",
            "É a coluna girando: o sinal da escoliose.",
            "Costuma não doer no começo: por isso o sinal é visual.",
            "Olha também: ombro mais alto? Cintura torta? Escápula saliente?",
            "É sinal, não diagnóstico: leve para avaliação com o ortopedista.",
            "No estirão da pré-adolescência, a curva pode mudar mais rápido.",
            "Manda pra quem tem pré-adolescente em casa.",
        ],
        "cta": "Manda pra quem tem pré-adolescente em casa.",
        "legenda": (
            "Escoliose não dói? No começo, a escoliose costuma não doer, por isso o sinal é visual, e quem "
            "vê é quem olha as costas: os pais, a escola, o pediatra. O teste das costas que você faz em "
            "casa: de pé, com os pés juntos, a criança inclina o tronco para a frente com os braços soltos e "
            "os joelhos esticados; você olha as costas por trás. Um lado mais alto que o outro é a rotação "
            "da coluna aparecendo: a coluna faz uma curva e gira junto."
            "\n\n"
            "Fique de olho também em um ombro mais alto que o outro, na cintura assimétrica ou numa escápula "
            "mais saliente. Viu? É sinal, não diagnóstico: quem confirma, decide se pede exame e define a "
            "conduta é o ortopedista. A escoliose aparece mais no estirão da pré-adolescência, e no estirão "
            "a curva pode mudar mais rápido; em casa, olhe as costas de tempos em tempos. E dor nas costas "
            "persistente na criança merece atenção: dor que acorda à noite, febre, perda de peso ou dor que "
            "piora e limita as atividades pedem avaliação na ortopedia pediátrica. A câmera lenta e as "
            "marcações do vídeo só ilustram o que olhar: não são exame nem diagnóstico."
            "\n\n"
            "Narração com voz digital (IA).\nDr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE "
            "137901"
        ),
    },
    {
        "id": "cf_var_andar",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "andar",
        "familia": "pediatria",
        "cena": "cf_var_andar",
        "gancho": ["SENTAR EM W:", "PODE OU NÃO PODE?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "CHECANDO",
            "VALIDADO",
            "DE VEZ EM QUANDO",
            "ANULADO",
            "JEITO CERTO",
            "ESPAÇO SEGURO",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Sentar em W: pode?",
            "Validado: de vez em quando, não vira deformidade. Só senta assim? Comenta na consulta.",
            "Comparar com o filho do vizinho que andou antes: pode?",
            "Anulado: o ritmo é individual.",
            "Treinar e cair, em espaço seguro: pode?",
            "Validado: cada queda calibra o equilíbrio.",
            "Não andar até uns dezoito meses, perder o que já fazia, cair cada vez mais ou tropeçar sempre do mesmo lado pede avaliação.",
            "Manda pra quem tem criança aprendendo a andar.",
        ],
        "cta": "Manda pra quem tem criança aprendendo a andar.",
        "legenda": (
            "Chama o VAR: nos primeiros anos, pode ou não pode? Sentar em W: pode, de vez em quando. As "
            "crianças escolhem essa posição porque é uma base larga e estável, que deixa as mãos livres para "
            "brincar, e numa criança que se desenvolve bem, sentar em W de vez em quando não vira "
            "deformidade. O bom senso é estimular variar a posição — e, se ela SÓ senta em W ou já tem "
            "outros sinais, comentar na consulta de ortopedia pediátrica."
            "\n\n"
            "Comparar com o filho do vizinho que andou antes: não pode. A maioria das crianças dá os "
            "primeiros passos entre 9 e 18 meses — janela ampla, então um pouco antes ou depois costuma ser "
            "normal. Comparar com outras crianças só gera ansiedade: o ritmo é individual."
            "\n\n"
            "Deixar treinar e cair, em espaço seguro: pode. Nos primeiros anos, cair é como o corpo calibra "
            "o equilíbrio — cada tombo ensina, e uma boa quantidade de quedas, sem mais nada, costuma ser "
            "normal. Em casa, ajuda espaço seguro para praticar."
            "\n\n"
            "A linha de alerta: não andar até por volta dos 18 meses, ou perder uma habilidade já "
            "conquistada, merece avaliação na ortopedia pediátrica. Nas quedas, o que muda o jogo é a "
            "tendência: cair cada vez mais (em vez de melhorar) ou tropeçar sempre do mesmo lado também são "
            "sinais que valem avaliação."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_hist_byron",
        "formato": "como_funciona",
        "serie": "História no osso",
        "tema": "pe_torto",
        "familia": "pediatria",
        "cena": "cf_hist_byron",
        "gancho": ["UM POETA FAMOSO,", "UM PÉ DIFERENTE"],
        "tela": [
            "HISTÓRIA NO OSSO",
            "NO PASSADO",
            "POETA",
            "LORD BYRON",
            "1791",
            "CARTA DA MÃE",
            "PÉ DIREITO",
            "PRA DENTRO",
            "MÉDICOS DA ÉPOCA",
            "PÉ TORTO",
            "?",
            "PÉ TORTO? AINDA SE DISCUTE",
            "O TRATAMENTO DOÍA",
            "APARELHO",
            "RECUSOU USAR",
            "HELESPONTO",
            "A NADO",
            "HOJE",
            "MANIPULAÇÃO SUAVE",
            "GESSOS",
            "aos poucos",
            "PÉ TORTO DO BEBÊ",
            "DESDE AS PRIMEIRAS SEMANAS",
            "ÓRTESE",
            "pra manter",
            "Diagnóstico de Byron: discutido",
            "Fonte: Hektoen International, 2018",
        ],
        "roteiro": [
            "Ele nasceu com o pé diferente. E virou um dos poetas mais famosos da história.",
            "Lord Byron. A mãe escreveu: o pé direito vira pra dentro.",
            "Médicos da época chamaram de pé torto. Até hoje se discute.",
            "Os tratamentos doíam. E o aparelho, ele se recusou a usar.",
            "Mesmo assim, atravessou um estreito a nado.",
            "Hoje, o pé torto tem manipulação suave e gessos, desde as primeiras semanas.",
            "Depois, uma órtese, pra manter.",
            "Manda pra quem tem um bebê com pé torto.",
        ],
        "cta": "Manda pra quem tem um bebê com pé torto.",
        "legenda": (
            "História no osso: Lord Byron, um dos poetas mais famosos da história, nasceu com uma deformidade "
            "na perna e no pé. Em 1791, a mãe escreveu numa carta que o pé direito dele virava para dentro. "
            "Médicos da época, como Hunter e Baillie, chamaram de pé torto, mas o diagnóstico é discutido até "
            "hoje: há outras hipóteses, como uma displasia ou uma alteração da coluna (disrafismo espinhal). "
            "Os tratamentos doíam, e ele se recusou a usar o aparelho. Mesmo assim, atravessou a nado o "
            "Helesponto."
            "\n\n"
            "Hoje, o tratamento do pé torto congênito começa nas primeiras semanas de vida, com manipulação "
            "suave e gessos seriados (método de Ponseti), e depois vem uma órtese de manutenção. Com o gesso, "
            "dedos roxos, pálidos ou frios, inchaço forte ou a criança muito agitada e chorando sem parar: "
            "isso não espera. Pronto-socorro na hora, avisando a equipe no caminho."
            "\n\n"
            "Fonte: Hektoen International, 2018 (JMS Pearce). Os desenhos são ilustrativos: não são retrato, "
            "exame nem diagnóstico."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_hist_mauri",
        "formato": "como_funciona",
        "serie": "História no osso",
        "tema": "consolidacao",
        "familia": "reconstrucao",
        "cena": "cf_hist_mauri",
        "gancho": ["UM EXPLORADOR E UM", "OSSO QUE NÃO COLAVA"],
        "tela": [
            "HISTÓRIA NO OSSO",
            "NÃO COLAVA",
            "NO PASSADO",
            "CARLO MAURI",
            "TÍBIA QUEBRADA",
            "NÃO COLOU",
            "INFECCIONOU",
            "O OSSO NÃO COLA",
            "PSEUDARTROSE",
            "INFECTADA",
            "1980",
            "ITÁLIA",
            "RÚSSIA",
            "DR. ILIZAROV",
            "O FOCO",
            "AOS POUCOS",
            "OSSO NOVO",
            "2 CM",
            "COLOU",
            "CADA CASO É ÚNICO",
            "NÃO É PROMESSA DE RESULTADO",
            "NA VOLTA",
            "MÉDICOS DE LECCO",
            "1981",
            "HOSPITAL DE LECCO",
            "PASSOU A USAR O MÉTODO",
            "HOJE",
            "Desenho ilustrativo: não é exame",
            "Fonte: Paley Institute",
        ],
        "roteiro": [
            "Um explorador italiano. E um osso que não colava.",
            "Carlo Mauri quebrou a tíbia esquiando. O osso não colou, e infeccionou.",
            "O nome disso: pseudartrose infectada.",
            "Em mil novecentos e oitenta, ele foi até a Rússia procurar o doutor Ilizarov.",
            "Com o aparelho, o foco foi alongado aos poucos, dois centímetros. E o osso colou.",
            "Na volta, contou aos médicos de Lecco. Em mil novecentos e oitenta e um, eles começaram a usar o método.",
            "Manda pra quem tem uma fratura que não cola.",
        ],
        "cta": "Manda pra quem tem uma fratura que não cola.",
        "legenda": (
            "História no osso: Carlo Mauri, explorador italiano e instrutor de esqui, foi atingido por outro "
            "esquiador e teve uma fratura exposta da tíbia. O osso não colou e infeccionou: é a pseudartrose "
            "infectada, e no caso dele veio com deformidade e encurtamento. Em março de 1980 ele foi a Kurgan, "
            "na Rússia, e em abril foi operado pelo Dr. Ilizarov. O foco, que era rígido, foi alongado aos "
            "poucos, 2 cm, e o osso consolidou. De volta à Itália, contou ao Dr. Villa, em Lecco, e em 1981 o "
            "hospital de lá começou a usar o método."
            "\n\n"
            "Essa é a história de uma pessoa, não uma promessa: o resultado varia, há riscos, e nem toda "
            "fratura que não cola se trata assim. A escolha é sempre caso a caso. Dor que persiste no local da "
            "fratura meses depois, ou a sensação de que a perna não sustenta: leve para avaliação com quem "
            "trata reconstrução óssea. Para quem usa fixador, sinais de infecção (secreção com pus ou mau "
            "cheiro, vermelhidão que aumenta ou dor nova) pedem contato precoce com a equipe; com febre, "
            "pronto-socorro."
            "\n\n"
            "Fonte: Paley Institute (Historical Vignettes). Os desenhos são ilustrativos: não são retrato, "
            "exame nem diagnóstico."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_ponta_pes2",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "ponta_pes",
        "familia": "pediatria",
        "cena": "cf_cameralenta_ponta_pes2",
        "gancho": ["CALCANHAR NO CHÃO:", "ENCOSTA OU NÃO?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "ENCOSTA?",
            "ATÉ UNS 3 ANOS: COSTUMA SER FASE",
            "NÃO DESCE PARADO",
            "SINAL",
            "LEVE PARA AVALIAÇÃO",
        ],
        "roteiro": [
            "Andou na ponta dos pés? Faz o teste parado, em câmera lenta.",
            "De pé, descalço: o calcanhar encosta no chão?",
            "Encostou, e só anda na ponta de vez em quando? Até uns três anos, costuma ser fase.",
            "Agora repara: o calcanhar não desce nem parado.",
            "Esse é o sinal: o tendão pode estar curto.",
            "Depois dos três anos, só de um lado, ou se piorou: leve para avaliação.",
            "Manda pra quem tem criança que anda na ponta.",
        ],
        "cta": "Manda pra quem tem criança que anda na ponta.",
        "legenda": (
            "Calcanhar no chão: encosta ou não? Quando a criança anda na ponta dos pés, vale olhar também "
            "com ela parada, de pé e descalça: o calcanhar desce e encosta no chão? Se encosta, e ela só anda "
            "na ponta de vez em quando, até uns 3 anos isso costuma ser uma fase do aprendizado da marcha, "
            "que tende a passar sozinha."
            "\n\n"
            "O sinal que muda a conversa é o calcanhar que não desce nem com a criança parada: pode indicar "
            "que o tendão de Aquiles e a panturrilha estão curtos. Leve para avaliação se a marcha na ponta "
            "continua depois dos 3 anos, se acontece só de um lado, se está piorando, ou se vem junto com "
            "demora para andar, quedas frequentes, dor, perda de algo que ela já fazia (como correr ou subir "
            "escada) ou atraso na fala. A avaliação ortopédica define a causa e o que fazer."
            "\n\n"
            "A câmera lenta, a luz sob o calcanhar e a marcação do tendão são só ilustrações: não são exame "
            "nem teste caseiro com valor de diagnóstico. Olhar a criança parada ajuda a decidir quando "
            "procurar avaliação."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_sever",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "esporte",
        "familia": "pediatria",
        "cena": "cf_cameralenta_sever",
        "gancho": ["DEPOIS DO FUTEBOL:", "OLHA O PASSO."],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "EVITA O CALCANHAR",
            "8 A 13 ANOS",
            "DOENÇA DE SEVER",
            "AJUSTE, NÃO PARADA",
            "ESQUEMA ILUSTRATIVO",
        ],
        "roteiro": [
            "Saiu do treino e foi pisando na ponta. De novo, em câmera lenta.",
            "Repara: ele evita apoiar o calcanhar.",
            "Entre os oito e os treze anos, a causa mais comum é a placa de crescimento do calcanhar inflamada: a doença de Sever.",
            "Costuma melhorar com ajuste do treino, alongamento e calçado adequado.",
            "Não precisa parar tudo, mas dor que piora ou não passa merece avaliação.",
            "Manda pra quem tem filho jogando bola.",
        ],
        "cta": "Manda pra quem tem filho jogando bola.",
        "legenda": (
            "Depois do futebol, a criança sai pisando na ponta e evita apoiar o calcanhar? Entre os 8 e os 13 "
            "anos, a causa mais comum de dor no calcanhar é a doença de Sever: uma inflamação da placa de "
            "crescimento na parte de trás do calcanhar, onde o tendão de Aquiles se prende. É frequente em quem "
            "corre e salta muito, como no futebol, e costuma aparecer nas fases de crescimento rápido."
            "\n\n"
            "Costuma melhorar com ajuste do treino (menos volume e impacto por um tempo), alongamento da "
            "panturrilha e calçado adequado, com bom apoio para o calcanhar. Na maioria das vezes não é preciso "
            "parar tudo. Mas dor que piora, que não passa, que acorda a criança à noite, que vem com inchaço ou "
            "que faz mancar merece avaliação, porque outras causas precisam ser descartadas. Com febre, procure "
            "atendimento no mesmo dia."
            "\n\n"
            "O esquema do calcanhar e a câmera lenta são ilustrativos: não são raio-x de paciente, exame nem "
            "teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_joelho_agacha",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "joelho",
        "familia": "pediatria",
        "cena": "cf_cameralenta_joelho_agacha",
        "gancho": ["AGACHA DEVAGAR:", "O JOELHO ENTRA?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "JOELHO PARA DENTRO",
            "FORÇA E CONTROLE",
            "FRACOS",
            "FORTES",
            "DÓI? INCHA? TRAVA?",
            "MERECE AVALIAÇÃO",
        ],
        "roteiro": [
            "Agachamento, de frente, em câmera lenta.",
            "Repara no joelho: ele escorrega para dentro na descida.",
            "No adolescente que treina, isso é comum e costuma ser força e controle, não osso.",
            "Quadril e coxa fracos deixam o joelho cair para dentro.",
            "Fortalecer com orientação costuma resolver.",
            "Mas se dói toda vez, incha ou trava: aí merece avaliação.",
            "Manda pra quem tem filho no esporte.",
        ],
        "cta": "Manda pra quem tem filho no esporte.",
        "legenda": (
            "Agachamento visto de frente, em câmera lenta: na descida, o joelho escorrega para dentro. No "
            "adolescente que treina, esse joelho que entra é comum e costuma ser questão de força e de "
            "controle do movimento, não de osso. Quando a musculatura do quadril e da coxa ainda está fraca "
            "para o que o treino pede, ela não segura o alinhamento, e o joelho cai para dentro na hora de "
            "dobrar."
            "\n\n"
            "O caminho costuma ser fortalecer com orientação de um profissional: exercícios para quadril e "
            "coxa, treino da técnica e progressão da carga. Mas alguns sinais mudam a conversa: dor toda vez "
            "que agacha ou treina, joelho que incha, que trava ou que falseia, dor que faz mancar ou que "
            "aparece também em repouso, ou joelho que fica para dentro mesmo parado em pé ou só de um lado. "
            "Aí o joelho merece avaliação ortopédica, sem esperar passar sozinho."
            "\n\n"
            "A linha dourada, a câmera lenta e os músculos que acendem no vídeo são desenhos para ilustrar o "
            "movimento: não são exame, nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_qualdosdois_perna_o",
        "formato": "qual_dos_dois",
        "serie": "Qual dos dois",
        "tema": "pernas_crianca",
        "familia": "pediatria",
        "cena": "cf_qualdosdois_perna_o",
        "gancho": ["PERNA EM O:", "FASE OU AVALIAÇÃO?"],
        "tela": [
            "QUAL DOS DOIS?",
            "A",
            "B",
            "2",
            "1",
            "SÓ DE UM LADO",
            "AUMENTOU",
            "DEPOIS DOS 2 ANOS",
            "1 ANO E MEIO",
            "AS DUAS IGUAIS",
            "COSTUMA SER FASE",
            "NA DÚVIDA, AVALIE",
        ],
        "roteiro": [
            "Perna em O: fase ou avaliação?",
            "Duas crianças, a mesma curva.",
            "Qual merece avaliação? A? Ou B?",
            "B! A curva é só de um lado e aumentou depois dos dois anos.",
            "E a A? Um ano e meio, as duas pernas iguais, andando bem: costuma ser fase, e endireita sozinha.",
            "Na dúvida, avalie.",
            "Manda pra quem está de olho na perninha do filho.",
        ],
        "cta": "Manda pra quem está de olho na perninha do filho.",
        "legenda": (
            "Perna em O: fase ou avaliação? Nos primeiros anos, as pernas arqueadas para fora são muito "
            "comuns, e a curva costuma endireitar sozinha com o crescimento, em geral por volta dos dois anos. "
            "O que tranquiliza é o conjunto: "
            "a criança pequena, por volta de um ano e meio, com as duas pernas iguais (a mesma curva dos "
            "dois lados) e andando bem. Aí costuma ser fase."
            "\n\n"
            "O que merece avaliação na ortopedia pediátrica é a curva só de um lado (uma perna diferente da "
            "outra) e a curva que aumenta, ou que continua, depois dos dois anos, em vez de melhorar. Também "
            "pedem avaliação a perna que dói, a criança que manca, quando há na família alguém com problema "
            "nos ossos ou com perna torta que precisou de tratamento, e a curva que chama muita atenção. Nesses casos, vale "
            "investigar a causa. Na dúvida, avalie."
            "\n\n"
            "As crianças e as curvas do vídeo são desenhos ilustrativos: não são exame, nem medida, nem teste "
            "para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_var_tenis",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "andar",
        "familia": "pediatria",
        "cena": "cf_var_tenis",
        "gancho": ["TÊNIS DA CRIANÇA:", "PODE OU NÃO PODE?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "LANCE 4",
            "CHECANDO",
            "ANULADO",
            "VALIDADO",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Comprar um número maior pra durar mais: pode?",
            "Anulado: sobra de pé faz tropeçar e muda o passo.",
            "Tênis leve, que dobra na frente: pode?",
            "Validado: o pé da criança precisa se mexer.",
            "Descalço em casa, no chão seguro: pode?",
            "Validado: fortalece o pé.",
            "Bota ortopédica para pé chato flexível, sem dor: pode?",
            "Anulado: não molda o arco.",
            "Manda pra quem vai comprar tênis pro filho.",
        ],
        "cta": "Manda pra quem vai comprar tênis pro filho.",
        "legenda": (
            "Chama o VAR: tênis da criança, pode ou não pode? Comprar um número maior para durar mais: não "
            "pode. A sobra na frente faz a criança tropeçar, o pé escorrega dentro do calçado e ela muda o "
            "jeito de pisar para segurar o tênis. O tamanho certo deixa só uma pequena folga na ponta, sem "
            "sobrar: vale experimentar com meia, no fim do dia, e conferir de novo a cada poucos meses, "
            "porque o pé da criança cresce rápido."
            "\n\n"
            "Tênis leve, que dobra na frente: pode. O pé da criança precisa se mexer: sola flexível, que "
            "dobra onde os dedos dobram, e calçado leve deixam a musculatura do pé trabalhar. Descalço em "
            "casa, em chão seguro: pode. Sentir o chão fortalece o pé, e não custa nada."
            "\n\n"
            "Bota ortopédica para pé chato flexível e sem dor: não pode. Ela não molda o arco: o arco se "
            "forma com o crescimento e com o movimento, e o pé chato flexível e sem dor costuma melhorar "
            "com o crescimento e, mesmo quando persiste, em geral não causa problema. O que merece "
            "avaliação com o ortopedista: pé que dói ou cansa a ponto de atrapalhar a brincadeira, pé "
            "durinho, pé chato só de um lado, calos ou feridas, tropeços frequentes ou um tênis que gasta "
            "muito diferente do outro."
            "\n\n"
            "Os desenhos são ilustrativos: não são exame nem teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_var_correr_fratura",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "gesso_placa",
        "familia": "pediatria",
        "cena": "cf_var_correr_fratura",
        "gancho": ["TIROU O GESSO:", "JÁ PODE CORRER?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "CHECANDO",
            "ANULADO",
            "VALIDADO",
            "POR ETAPAS",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Tirou o gesso hoje e já quer correr: pode?",
            "Anulado: o osso colou, mas ainda está ganhando força.",
            "Perna fina e rígida nos primeiros dias: pode?",
            "Validado: é o músculo parado; volta com movimento.",
            "Voltar ao esporte por etapas, com liberação: pode?",
            "Validado: é o caminho mais seguro.",
            "Dor que aumenta, inchaço ou mancar que não melhora: avaliação.",
            "Manda pra quem acabou de tirar o gesso.",
        ],
        "cta": "Manda pra quem acabou de tirar o gesso.",
        "legenda": (
            "Chama o VAR: tirou o gesso, pode ou não pode? Tirou o gesso hoje e já quer correr: não pode. "
            "Quando o gesso sai, o osso já colou, mas ainda está ganhando força: ele continua se "
            "remodelando por meses, e a volta ao impacto (correr, pular, jogar bola) tem o tempo "
            "que a equipe orienta para cada fratura."
            "\n\n"
            "Perna fina e rígida nos primeiros dias: pode, é esperado. É o músculo que ficou parado e a "
            "articulação que ficou sem mexer. Com movimento no dia a dia, e com os exercícios orientados "
            "quando a equipe indica, a força e a mobilidade voltam aos poucos. Voltar ao esporte por "
            "etapas, com liberação: pode. Primeiro andar bem, depois atividades leves e só então correr e "
            "treinar, com a liberação de quem acompanha a fratura: é o caminho mais seguro."
            "\n\n"
            "O que pede avaliação: dor que aumenta em vez de diminuir, inchaço que não cede, mancar que não "
            "melhora com os dias, dor forte num ponto do osso, dormência ou formigamento, pé frio ou "
            "arroxeado, ou ferida na pele que estava sob o gesso. Nesses casos, procure a equipe que "
            "acompanha a fratura antes de seguir."
            "\n\n"
            "Os desenhos são ilustrativos: não são exame nem teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    # ------------------------------------------------------------ lote de animação 28/11/2026 (lote D)
    {
        "id": "cf_mito_colou_torto",
        "formato": "mito_na_prova",
        "serie": "Mito na prova",
        "tema": "fratura_crianca",
        "familia": "pediatria",
        "cena": "cf_mito_colou_torto",
        "gancho": ["COLOU TORTO:", "FICA ASSIM PRA SEMPRE?"],
        "tela": [
            "TESTE",
            "MITO OU VERDADE?",
            "MITO",
            "VERDADE",
            "CRESCE E SE REFAZ",
            "COM O TEMPO",
            "MITO, NA MAIORIA",
            "MAIS NOVA",
            "PLACA DE CRESCIMENTO",
            "MAIS CORRIGE",
            "GIRO TORTO",
            "DESVIO GRANDE",
            "PRECISA DE AVALIAÇÃO",
        ],
        "roteiro": [
            "Osso de criança colou um pouco torto. Vamos pôr à prova.",
            "O osso da criança cresce e se refaz.",
            "Com o tempo, ele vai se remodelando e alinhando sozinho.",
            "Veredito: mito, na maioria das vezes. Quanto mais nova a criança e mais perto da placa de crescimento, mais ele corrige.",
            "Mas giro torto e desvio grande não se corrigem sozinhos: precisam de avaliação.",
            "Manda pra quem tem filho com fratura.",
        ],
        "cta": "Manda pra quem tem filho com fratura.",
        "legenda": (
            "Mito na prova: o osso da criança colou um pouco torto, e agora fica assim pra sempre? Na maioria "
            "das vezes, não. O osso da criança cresce e se refaz o tempo todo: é a remodelação. Ao longo dos "
            "meses, ele acrescenta osso de um lado, retira do outro e vai se alinhando sozinho, por isso uma "
            "pequena angulação depois da consolidação costuma ser aceita e acompanhada."
            "\n\n"
            "Quanto mais nova a criança e quanto mais perto da placa de crescimento (a área de cartilagem "
            "perto da ponta do osso) estiver a fratura, maior a capacidade de correção, principalmente nas "
            "placas que crescem mais, como a do punho e a do ombro. No cotovelo, por exemplo, essa correção é "
            "pequena. Ajuda também quando o "
            "desvio está no mesmo sentido em que a articulação vizinha dobra. Já o giro torto (a rotação, em "
            "que o osso colou virado em torno do próprio eixo) e o desvio grande não se corrigem sozinhos, e "
            "fratura que envolve a articulação ou a própria placa de crescimento também pede outro cuidado, "
            "porque pode mexer no crescimento daquele osso. É por isso que o ortopedista avalia "
            "o tipo de fratura e a idade antes de decidir o tratamento."
            "\n\n"
            "Sinais que pedem avaliação: perna ou braço com curva visível que não melhora com o tempo, pé ou mão "
            "apontando para o lado, dor que continua, mancar, dificuldade para mexer a articulação, ou uma perna "
            "ou um braço ficando mais curto que o outro. Os "
            "desenhos do vídeo são ilustrativos: não são exame nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_palmilha_perna_curta",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "discrepancia",
        "familia": "reconstrucao",
        "cena": "cf_palmilha_perna_curta",
        "gancho": ["UMA PERNA MAIS CURTA:", "QUANDO A PALMILHA BASTA?"],
        "tela": [
            "DIFERENÇA PEQUENA",
            "É COMUM",
            "QUANDO DÁ SINTOMA",
            "ELEVAÇÃO NO CALÇADO",
            "DENTRO DO TÊNIS",
            "NA SOLA",
            "NÃO CORRIGE O OSSO",
            "EQUILIBRA O APOIO",
            "DIFERENÇA MAIOR",
            "PLANO COM O ORTOPEDISTA",
        ],
        "roteiro": [
            "Uma perna mais curta que a outra: quando a palmilha basta?",
            "Diferença pequena é comum, e muitas vezes nem precisa de nada.",
            "Quando dá sintoma ou altera o passo, uma elevação no calçado compensa a diferença.",
            "Pode ser dentro do tênis ou na sola, conforme a altura.",
            "Não corrige o osso: equilibra o apoio.",
            "Diferença maior, ou que aumenta com o crescimento, pede um plano feito com o ortopedista.",
            "Manda pra quem tem uma perna mais curta.",
        ],
        "cta": "Manda pra quem tem uma perna mais curta.",
        "legenda": (
            "Uma perna mais curta que a outra (discrepância de membros) é mais comum do que parece, e a "
            "diferença pequena muitas vezes não dá sintoma nenhum nem precisa de tratamento. Quando ela "
            "incomoda (por exemplo, dor nas costas ou no quadril, cansaço ao andar, mancar) ou altera o jeito de andar, uma elevação "
            "no calçado compensa a diferença: a bacia fica mais nivelada e o apoio se distribui melhor entre "
            "as duas pernas."
            "\n\n"
            "A elevação pode ir dentro do tênis, como uma palmilha, ou na sola do calçado, quando a altura "
            "necessária não cabe lá dentro. Quem define o tipo e a altura (às vezes só parte da diferença) é o ortopedista, depois de medir a "
            "diferença na avaliação. Importante: a palmilha não corrige o osso. Ela equilibra o apoio enquanto "
            "é usada."
            "\n\n"
            "Diferença maior, ou que aumenta com o crescimento da criança, pede um plano feito com o "
            "ortopedista, com acompanhamento até o fim do crescimento; cada caso tem a sua conduta. Fique "
            "atento a mancar que aparece ou piora, dor no quadril ou na coluna e diferença que cresce rápido: "
            "nesses casos, procure avaliação ortopédica. "
            "Os desenhos do vídeo são ilustrativos: não são exame nem teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    # ------------------------------------------------------------ lote de animação 28/11/2026 (frear o crescimento / haste)
    {
        "id": "cf_frear_crescimento",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "discrepancia",
        "familia": "reconstrucao",
        "cena": "cf_frear_crescimento",
        "gancho": ["NA CRIANÇA DÁ PARA", "FREAR UM LADO?"],
        "tela": [
            "LADO QUE CRESCE MAIS",
            "PLACAS DE CRESCIMENTO",
            "PERTO DO JOELHO",
            "CIRURGIA PEQUENA",
            "TRAVA A PLACA",
            "NA HORA CERTA",
            "O OUTRO LADO ALCANÇA",
            "O SEGREDO É O TEMPO",
            "IDADE ÓSSEA",
            "QUANTO FALTA CRESCER",
            "MEDIÇÃO AO LONGO DOS ANOS",
            "desenho ilustrativo",
        ],
        "roteiro": [
            "Na criança com uma perna maior que a outra, dá para frear o lado que cresce mais.",
            "O osso cresce pelas placas de crescimento, perto do joelho.",
            "Numa cirurgia pequena, se trava a placa do lado mais comprido, na hora certa.",
            "O outro lado segue crescendo e alcança.",
            "O segredo é o tempo: a conta usa a idade óssea e quanto ainda falta crescer.",
            "Por isso a medição se repete ao longo dos anos.",
            "Manda pra quem acompanha o crescimento de um filho.",
        ],
        "cta": "Manda pra quem acompanha o crescimento de um filho.",
        "legenda": (
            "Na criança que ainda está crescendo, uma diferença de comprimento entre as pernas pode, em alguns "
            "casos, ser tratada freando o crescimento do lado mais comprido. O osso cresce pelas placas de "
            "crescimento (as fises), e as que ficam perto do joelho, no fim do fêmur e no começo da tíbia, "
            "respondem por boa parte do crescimento da perna. Numa cirurgia pequena, a placa de crescimento do "
            "lado mais comprido é travada: com pequenas placas de metal ou grampos, ou com o fechamento "
            "definitivo dessa placa, conforme o caso. O outro lado segue crescendo e alcança."
            "\n\n"
            "O segredo é o tempo. A decisão leva em conta a idade óssea (que pode ser diferente da idade no "
            "documento) e quanto de crescimento ainda resta. Travar cedo demais pode corrigir além do "
            "necessário; tarde demais, sobra diferença. Por isso a medição das pernas se repete ao longo dos "
            "anos, e a época certa é decidida caso a caso, com a equipe. Depois que o crescimento termina, essa "
            "opção deixa de ser possível."
            "\n\n"
            "Vale levar a criança para avaliação se ela manca, pisa mais na ponta de um pé, tem a bacia mais "
            "baixa de um lado, fica em pé com um joelho dobrado, ou se a família nota uma perna maior que a outra. Os desenhos são ilustrativos: "
            "não são exame, medida nem teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_haste_alonga",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "fixador_haste",
        "familia": "reconstrucao",
        "cena": "cf_haste_alonga",
        "gancho": ["ALONGAR O OSSO", "SEM APARELHO POR FORA?"],
        "tela": [
            "HASTE POR DENTRO",
            "CORTE PLANEJADO",
            "cerca de",
            "1 MM POR DIA",
            "OSSO NOVO",
            "A INDICAÇÃO DEPENDE DE",
            "OSSO",
            "IDADE",
            "CASO",
            "FIXADOR EXTERNO",
            "HASTE",
            "MESMA BIOLOGIA",
            "desenho ilustrativo",
        ],
        "roteiro": [
            "Dá para alongar um osso sem aparelho por fora?",
            "Em alguns casos, sim: com uma haste que alonga por dentro do osso.",
            "O osso é cortado no ponto planejado, e a haste vai abrindo devagar, cerca de um milímetro por dia.",
            "No espaço, o corpo forma osso novo, como no fixador.",
            "A indicação depende do osso, da idade e do caso.",
            "Fixador externo e haste são ferramentas diferentes para a mesma biologia.",
            "Manda pra quem está pesquisando alongamento ósseo.",
        ],
        "cta": "Manda pra quem está pesquisando alongamento ósseo.",
        "legenda": (
            "Em alguns casos, o alongamento ósseo pode ser feito com uma haste que fica por dentro do osso, no "
            "canal medular, em vez de um fixador por fora. O princípio é o mesmo: o osso é cortado num ponto "
            "planejado (a osteotomia) e as duas partes se afastam devagar, cerca de 1 mm por dia, em pequenos "
            "ajustes. No espaço que se abre, o corpo forma osso novo, que depois endurece. É a mesma biologia do "
            "fixador externo."
            "\n\n"
            "A haste não serve para todos. A indicação depende de qual osso, da idade (na criança, as placas de "
            "crescimento e o tamanho do osso pesam na escolha), de deformidades associadas e da história de cada "
            "paciente. Fixador externo e haste são ferramentas diferentes: a escolha é feita caso a caso, com a "
            "equipe."
            "\n\n"
            "Durante o alongamento, por qualquer método, dor intensa e progressiva, formigamento, perda de força, "
            "dificuldade crescente de mexer a articulação vizinha, febre, vermelhidão ou secreção na ferida, "
            "inchaço súbito da perna ou falta de ar pedem contato precoce com a equipe. Os "
            "desenhos são ilustrativos: não são exame nem retrato de um tratamento real."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_hist_smith",
        "formato": "como_funciona",
        "serie": "História no osso",
        "tema": "osteomielite",
        "familia": "pediatria",
        "cena": "cf_hist_smith",
        "gancho": ["UM MENINO DE 7 ANOS", "E UMA PERNA EM RISCO"],
        "tela": [
            "HISTÓRIA NO OSSO",
            "NO PASSADO",
            "MENINO DE 7 ANOS",
            "MÉDICOS DA ÉPOCA",
            "PERNA EM RISCO",
            "1813",
            "FEBRE TIFOIDE",
            "INFECÇÃO NO OSSO",
            "OSTEOMIELITE",
            "NOME DE HOJE",
            "NATHAN SMITH",
            "OSSO DOENTE",
            "SEM ANESTESIA",
            "PERNA SALVA",
            "MANCOU",
            "JOSEPH SMITH",
            "IGREJA MÓRMON",
            "HOJE",
            "ANTIBIÓTICO",
            "CIRURGIA QUANDO PRECISA",
            "FEBRE + DOR NO OSSO",
            "NÃO APOIA A PERNA",
            "PRONTO-SOCORRO",
            "Desenho ilustrativo: não é retrato",
            "Fonte: Wirthlin, BYU Studies, 1981",
        ],
        "roteiro": [
            "Um menino de sete anos. E uma perna que os médicos queriam amputar.",
            "Mil oitocentos e treze. Depois de uma febre tifoide, a infecção chegou ao osso.",
            "Hoje chamamos de osteomielite.",
            "O cirurgião Nathan Smith tirou os pedaços de osso doente. Sem anestesia.",
            "A perna foi salva. Ele mancou pelo resto da vida.",
            "O menino era Joseph Smith, que fundaria a igreja mórmon.",
            "Hoje: antibiótico e, quando precisa, cirurgia.",
            "Criança com febre e dor no osso, ou que não apoia a perna? Pronto-socorro.",
            "Manda pra quem tem filho pequeno.",
        ],
        "cta": "Manda pra quem tem filho pequeno.",
        "legenda": (
            "História no osso: em 1813, nos Estados Unidos, um menino de sete anos adoeceu com febre tifoide, "
            "numa epidemia que atingiu a família inteira. Depois da febre, a infecção chegou ao osso da perna "
            "esquerda, entre o joelho e o tornozelo: o que hoje chamamos de osteomielite. Os médicos que o "
            "examinaram propuseram amputar a perna. Segundo o relato da família e o estudo de Wirthlin, o "
            "cirurgião Nathan Smith fez uma operação que era nova "
            "para a época: abriu a perna e retirou os pedaços de osso doente. Ainda não existia anestesia, e o "
            "menino recusou até a bebida alcoólica oferecida para a dor. A perna foi salva; ele andou de "
            "muletas por alguns anos e levou um leve mancar para a vida adulta. O menino era Joseph Smith, que "
            "mais tarde fundaria a igreja mórmon (A Igreja de Jesus Cristo dos Santos dos Últimos Dias)."
            "\n\n"
            "Hoje, a osteomielite se trata com antibiótico e, quando precisa, com cirurgia para drenar a "
            "infecção ou retirar o osso doente, e quanto antes o tratamento começa, melhor. Na criança, a "
            "infecção costuma chegar ao osso pelo sangue. Sinais de alerta: febre com dor num ponto do osso, "
            "inchaço ou calor no local, mancar de repente ou não querer apoiar a perna (no bebê, parar de mexer "
            "um braço ou uma perna, mesmo sem febre). Com esses sinais, pronto-socorro: não espere passar."
            "\n\n"
            "Fonte: LeRoy S. Wirthlin, BYU Studies, 1977 e 1981 (\"Nathan Smith (1762–1828): Surgical "
            "Consultant to Joseph Smith\" e \"Joseph Smith's Boyhood Operation: An 1813 Surgical Success\"). "
            "Os desenhos são ilustrativos: não são retrato, exame nem diagnóstico, nem servem de teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_mancando_resfriado",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "mancando",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_mancando_resfriado",
        "gancho": ["ACORDOU MANCANDO", "DEPOIS DE UM RESFRIADO?"],
        "tela": [
            "desenho ilustrativo",
            "QUADRIL",
            "INFLAMAÇÃO PASSAGEIRA",
            "SINOVITE TRANSITÓRIA",
            "LÍQUIDO NA ARTICULAÇÃO",
            "DÓI PARA APOIAR",
            "COSTUMA MELHORAR",
            "REPOUSO",
            "ACOMPANHAMENTO",
            "FEBRE",
            "NÃO CONSEGUE PISAR",
            "PRONTO-SOCORRO",
            "NO MESMO DIA",
            "INFECÇÃO NA ARTICULAÇÃO",
            "NÃO ESPERA",
        ],
        "roteiro": [
            "A criança acordou mancando, dias depois de um resfriado?",
            "Pode ser uma inflamação passageira do quadril, mais comum entre os três e os dez anos.",
            "Junta líquido na articulação, e a perna dói para apoiar.",
            "Costuma melhorar em uma ou duas semanas, com repouso e acompanhamento.",
            "Mas com febre, ou se ela não consegue pisar de jeito nenhum: pronto-socorro no mesmo dia.",
            "Pode ser infecção na articulação, e essa não espera.",
            "Manda pra quem tem criança pequena em casa.",
        ],
        "cta": "Manda pra quem tem criança pequena em casa.",
        "legenda": (
            "Criança que acorda mancando, ou reclamando de dor na virilha, na coxa ou até no joelho, dias ou "
            "poucas semanas depois de um resfriado ou de outra virose, pode estar com sinovite transitória do "
            "quadril: uma inflamação passageira da membrana que reveste a articulação, a causa mais comum de "
            "quadril dolorido sem trauma na criança, mais frequente entre os três e os dez anos. Junta um pouco "
            "de líquido dentro do quadril, a articulação fica distendida e a criança evita apoiar a perna ou "
            "anda mancando."
            "\n\n"
            "Na maioria das vezes melhora em uma ou duas semanas, com repouso relativo, remédio para dor e "
            "inflamação quando o médico indicar e acompanhamento até voltar a andar normalmente. O diagnóstico é "
            "de exclusão: quem confirma é o médico, que examina a criança e, quando precisa, pede exames de "
            "sangue e de imagem para afastar outras causas."
            "\n\n"
            "Sinais de alerta: febre, criança que não consegue pisar de jeito nenhum, que piora em vez de "
            "melhorar, que fica abatida ou não deixa mexer a perna. Com febre ou recusa total de apoio, "
            "pronto-socorro no mesmo dia: pode ser artrite séptica (infecção dentro da articulação), uma das "
            "urgências da ortopedia pediátrica, que precisa de tratamento rápido para proteger o quadril. "
            "Os desenhos são ilustrativos: não são exame nem retrato de um caso real, nem servem de teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_torcicolo_bebe",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "outros",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_torcicolo_bebe",
        "gancho": ["CABEÇA SEMPRE DE LADO:", "TORCICOLO NO BEBÊ?"],
        "tela": [
            "CABEÇA INCLINADA",
            "SEMPRE PARA O MESMO LADO",
            "TORCICOLO CONGÊNITO",
            "MÚSCULO DO PESCOÇO",
            "MAIS CURTO",
            "PUXA A CABEÇA",
            "EM MUITOS BEBÊS",
            "CAROCINHO",
            "FISIOTERAPIA",
            "QUANTO MAIS CEDO",
            "MELHOR COSTUMA SER A RESPOSTA",
            "A MAIORIA NÃO PRECISA DE CIRURGIA",
            "APARECEU DE REPENTE",
            "COM FEBRE",
            "DEPOIS DE UMA QUEDA",
            "PRONTO-SOCORRO",
            "desenho ilustrativo",
        ],
        "roteiro": [
            "O bebê fica com a cabeça sempre inclinada para o mesmo lado?",
            "Pode ser torcicolo congênito: um músculo do pescoço, mais curto, puxa a cabeça.",
            "Em muitos bebês, dá para sentir um carocinho nele.",
            "Quanto mais cedo começa a fisioterapia, melhor costuma ser a resposta, e a maioria não precisa de cirurgia.",
            "Se apareceu de repente, com febre ou depois de uma queda: pronto-socorro.",
            "Manda pra quem está com um bebê novinho.",
        ],
        "cta": "Manda pra quem está com um bebê novinho.",
        "legenda": (
            "Bebê que mantém a cabeça sempre inclinada para o mesmo lado pode ter torcicolo congênito. Um "
            "músculo do pescoço, o esternocleidomastóideo, que vai de trás da orelha até o osso do peito e a "
            "clavícula, fica mais curto e puxa a cabeça: ela inclina para o lado desse músculo, e o queixo "
            "costuma virar para o outro lado. Em muitos bebês dá para sentir um carocinho no músculo, nas "
            "primeiras semanas de vida. Às vezes a cabeça fica também mais achatada de um lado."
            "\n\n"
            "O tratamento costuma começar pela fisioterapia, com alongamentos e orientação de posição feitos "
            "junto com a família, e quanto mais cedo começa, melhor costuma ser a resposta. A maioria dos "
            "bebês não precisa de cirurgia: num estudo que acompanhou 821 bebês com torcicolo congênito "
            "(Cheng e colaboradores, 2001), 42 foram operados. Na consulta, o ortopedista pediátrico também "
            "examina o quadril, porque os dois problemas podem aparecer juntos."
            "\n\n"
            "Torcicolo que aparece de repente, com febre ou depois de uma queda pode ter outra causa e é motivo "
            "para pronto-socorro. Procure atendimento logo também se houver vômitos, moleza, choro forte ao "
            "mexer o pescoço, dificuldade para mamar ou se o bebê parar de mexer um braço. Os desenhos são "
            "ilustrativos: não são exame, retrato de um bebê real nem teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_var_gesso_ferias",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "gesso_placa",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_var_gesso_ferias",
        "gancho": ["GESSO NAS FÉRIAS:", "PODE OU NÃO PODE?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "LANCE 4",
            "CHECANDO",
            "ANULADO",
            "VALIDADO",
            "SÓ COM LIBERAÇÃO",
            "ROXOS",
            "FRIOS",
            "DORMENTES",
            "PRONTO-SOCORRO NA HORA",
            "CHAMA O VAR",
            "DESENHO ILUSTRATIVO",
        ],
        "roteiro": [
            "Chama o VAR! Entrar na piscina com saco plástico no gesso: pode?",
            "Anulado: se entra água, o forro fica úmido e machuca a pele.",
            "Gesso na areia da praia: pode?",
            "Anulado: o grão entra e vira ferida.",
            "Avião logo depois de engessar: pode?",
            "Só com liberação: nos primeiros dias o membro incha. Pergunte a quem engessou e à companhia aérea.",
            "Passear com a perna apoiada para cima: pode?",
            "Validado!",
            "Dedos roxos, frios ou dormentes: pronto-socorro na hora.",
            "Manda pra quem vai viajar engessado.",
        ],
        "cta": "Manda pra quem vai viajar engessado.",
        "legenda": (
            "Chama o VAR: gesso nas férias, pode ou não pode? Entrar na piscina com saco plástico no gesso: "
            "não pode. O saco não garante vedação: se entra água, o forro macio que fica por baixo do gesso "
            "fica úmido, demora a secar e machuca a pele. Gesso na areia da praia também não: o grão entra "
            "pelas bordas, fica raspando a pele por baixo do gesso e pode virar ferida."
            "\n\n"
            "Avião logo depois de engessar: só com liberação. Nos primeiros dias o membro engessado costuma "
            "inchar, e o gesso não acompanha o inchaço. Pergunte a quem engessou se já pode viajar e confira "
            "a regra da companhia aérea: muitas pedem um intervalo depois do gesso, e esse tempo varia. "
            "Passear com a perna apoiada para cima: pode, e ajuda a diminuir o inchaço."
            "\n\n"
            "Sinais de alerta: dedos roxos, frios ou dormentes, dor que só aumenta ou gesso que ficou "
            "apertado. Nesses casos, pronto-socorro na hora, mesmo no meio da viagem."
            "\n\n"
            "Os desenhos são ilustrativos: não são exame nem teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_fio_fino_peso",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "fixador_haste",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_fio_fino_peso",
        "gancho": ["FIO FINO SEGURA", "O PESO DO CORPO?"],
        "tela": [
            "FIO FINO",
            "PESO DO CORPO",
            "RODA DE BICICLETA",
            "RAIO FINO",
            "ESTICADO",
            "FIXADOR CIRCULAR",
            "FIO",
            "OSSO",
            "ESTICADOS NO ANEL",
            "CRUZADOS",
            "SEGURAM O OSSO NO LUGAR",
            "SE MEXE",
            "UM POUQUINHO",
            "A CADA PASSO",
            "ESTIMULA A COLAR",
            "QUANTO PESO?",
            "QUANDO?",
            "DEPENDE DO PLANO DE CADA CASO",
            "desenho ilustrativo",
        ],
        "roteiro": [
            "Como um fio tão fino ajuda a segurar o peso do corpo?",
            "É o segredo da roda de bicicleta: o raio é fino, mas está esticado.",
            "No fixador circular, os fios atravessam o osso e são esticados num anel.",
            "Cruzados e esticados, eles seguram o osso no lugar.",
            "E ainda deixam o osso se mexer um pouquinho a cada passo, o que estimula ele a colar.",
            "Quanto peso pôr, e quando, depende do plano de cada caso.",
            "Manda pra quem usa ou vai usar fixador.",
        ],
        "cta": "Manda pra quem usa ou vai usar fixador.",
        "legenda": (
            "Quem vê o fixador circular pela primeira vez estranha: como fios tão finos conseguem segurar o "
            "osso, e ainda com a pessoa apoiando o pé no chão? O princípio é o mesmo da roda de bicicleta. "
            "Cada raio, sozinho, é fino e se dobraria fácil; esticado entre o cubo e o aro, junto com os "
            "outros, ele deixa a roda firme o bastante para carregar uma pessoa."
            "\n\n"
            "No fixador circular, os fios atravessam o osso e são presos e esticados no anel, com uma "
            "tensão controlada pela equipe na cirurgia. Em cada anel, os fios passam cruzados, em ângulos "
            "diferentes: cruzados e esticados, eles seguram o osso no lugar. E ainda há um detalhe "
            "importante: os fios esticados cedem um pouquinho quando o peso chega, como uma cama elástica, "
            "e o osso se mexe um tiquinho no sentido do seu comprimento a cada passo. Esse micromovimento "
            "controlado é um estímulo para o osso colar. Quanto peso pôr, e quando, quem define é a equipe, "
            "pelo plano de cada caso: não existe uma regra igual para todo mundo."
            "\n\n"
            "Durante o tratamento com fixador, procure a equipe logo se houver dor que piora muito, "
            "vermelhidão, calor, secreção ou cheiro forte em volta de um fio, febre, um fio que parece "
            "frouxo ou uma peça solta, formigamento ou perda de força no pé. E não ajuste nem aperte peça "
            "por conta própria. Os desenhos são ilustrativos: não são exame nem retrato de um tratamento real."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_osso_nuvem",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "alongamento",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_osso_nuvem",
        "gancho": ["OSSO NOVO NO RAIO-X:", "POR QUE PARECE NUVEM?"],
        "tela": [
            "RAIO-X (ESQUEMA)",
            "desenho ilustrativo",
            "ESPAÇO ESCURO",
            "?",
            "OSSO NOVO",
            "SE FORMANDO",
            "POUCO CÁLCIO",
            "QUASE NÃO MOSTRA",
            "COM AS SEMANAS",
            "NUVEM CLARA",
            "CÁLCIO CHEGANDO",
            "NUVEM DENSA",
            "PAREDE DO OSSO",
            "FRENTE",
            "PERFIL",
            "QUASE TODA A VOLTA",
            "AJUDA A DECIDIR",
            "A HORA DE TIRAR O APARELHO",
        ],
        "roteiro": [
            "No começo do alongamento, o raio-X mostra um espaço escuro. Cadê o osso novo?",
            "Ele já está se formando, mas tem pouco cálcio, e o raio-X quase não mostra.",
            "Com as semanas, aparece uma nuvem clara: é o cálcio chegando.",
            "A nuvem vai ficando densa, até formar a parede do osso.",
            "É essa parede, vista em quase toda a volta, que ajuda a decidir a hora de tirar o aparelho.",
            "Manda pra quem está no meio de um alongamento ósseo.",
        ],
        "cta": "Manda pra quem está no meio de um alongamento ósseo.",
        "legenda": (
            "No alongamento ósseo, o osso é cortado e as duas partes se afastam devagar. No começo, o "
            "raio-X mostra um espaço escuro entre elas, e isso costuma assustar. Mas o osso novo (o "
            "regenerado) já está se formando ali: no início ele é um tecido com pouco cálcio, e o raio-X "
            "quase não mostra o que tem pouco cálcio."
            "\n\n"
            "Com as semanas, o cálcio vai chegando e aparece uma nuvem clara no espaço, em geral primeiro "
            "perto das pontas do osso. A nuvem vai ficando densa até formar a parede do osso (a cortical). "
            "Para decidir a hora de tirar o aparelho, a equipe procura essa parede contínua em quase toda a "
            "volta do osso: a referência usual é ver três das quatro corticais nas incidências de frente e de "
            "perfil, junto com a avaliação clínica. O tempo varia de pessoa para pessoa, e é por isso que "
            "os raios-X de controle fazem parte do tratamento."
            "\n\n"
            "Durante o alongamento, dor intensa e progressiva, formigamento, perda de força, febre, "
            "vermelhidão ou secreção em volta dos pinos, ou dificuldade crescente de mexer a articulação "
            "vizinha pedem contato precoce com a equipe. Os desenhos são ilustrativos: o raio-X da animação "
            "é um esquema, não é exame nem retrato de um tratamento real."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_pula_pula",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "fratura_crianca",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_cameralenta_pula_pula",
        "gancho": ["DOIS NO PULA-PULA:", "QUEM SE MACHUCA?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "GRANDE",
            "PEQUENO",
            "A LONA AFUNDA",
            "A LONA VOLTA",
            "FORÇA QUE NÃO É DELE",
            "CAI TORTO",
            "QUEM MAIS SE MACHUCA",
            "UM DE CADA VEZ",
            "ANTES DOS SEIS ANOS",
            "NUNCA PULAR",
            "ACADEMIA AMERICANA DE PEDIATRIA",
            "DESENHO ILUSTRATIVO",
        ],
        "roteiro": [
            "Dois no pula-pula: um grande e um pequeno. Agora, em câmera lenta.",
            "O grande cai, e a lona afunda.",
            "O pequeno chega bem na hora em que ela volta.",
            "Ele é jogado para cima com uma força que não é dele, e cai torto.",
            "Por isso, o menor é quem mais se machuca.",
            "Um de cada vez é a regra. E, antes dos seis anos, a Academia Americana de Pediatria diz para nunca pular.",
            "Manda pra quem vai alugar um para a festa.",
        ],
        "cta": "Manda pra quem vai alugar um para a festa.",
        "legenda": (
            "Dois no pula-pula, um grande e um pequeno, vistos em câmera lenta. A lona é uma só: quando o maior "
            "cai, ela afunda, e o afundamento se espalha pela lona inteira. Se o menor toca a lona bem na hora "
            "em que ela volta, ele é jogado para cima com uma força que não é dele, mais alto do que o próprio "
            "pulo, e tende a cair torto. Por isso, quando crianças de tamanhos diferentes pulam juntas, o menor "
            "é quem mais se machuca."
            "\n\n"
            "Um de cada vez é a regra. E, antes dos seis anos, a Academia Americana de Pediatria (AAP) diz para "
            "nunca pular: é a faixa de idade com mais risco de lesão no pula-pula. A AAP desaconselha o "
            "pula-pula para criança de qualquer idade; se uma criança maior for pular, a orientação é uma de "
            "cada vez, com um adulto olhando o tempo todo. Fonte: AAP, healthychildren.org "
            "(“Trampolines: What You Need to Know”) e a declaração oficial da AAP sobre segurança no trampolim "
            "(Pediatrics, 2012)."
            "\n\n"
            "Depois de uma queda, procure avaliação se a dor não passa, se a criança não quer apoiar o pé ou "
            "mexer o braço, se passa a mancar ou se há inchaço ou deformidade. Pancada na cabeça ou no "
            "pescoço: pronto-socorro. As crianças, a lona e a câmera lenta do vídeo são desenhos ilustrativos, "
            "não são imagem de paciente."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cisto_joelho",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "joelho",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_cisto_joelho",
        "gancho": ["CAROÇO ATRÁS DO JOELHO", "DA CRIANÇA: É GRAVE?"],
        "tela": [
            "CAROÇO MACIO",
            "CISTO",
            "BOLSINHA COM LÍQUIDO",
            "PARECIDO COM O DA ARTICULAÇÃO",
            "COSTUMA NÃO DOER",
            "EM MUITAS CRIANÇAS",
            "SOME SOZINHO",
            "MESES OU ANOS",
            "NA MAIORIA DAS VEZES",
            "ACOMPANHAR",
            "SEM OPERAR",
            "CAROÇO DURO",
            "VERMELHO",
            "CRESCE RÁPIDO",
            "DOR QUE ACORDA À NOITE",
            "AVALIAÇÃO SEM DEMORA",
            "desenho ilustrativo",
        ],
        "roteiro": [
            "Apareceu um caroço macio atrás do joelho da criança?",
            "Em geral é um cisto: uma bolsinha com líquido parecido com o da articulação.",
            "Costuma não doer e, em muitas crianças, some sozinho, às vezes depois de meses ou anos.",
            "Por isso, na maioria das vezes se acompanha, sem operar.",
            "Caroço duro, vermelho, que cresce rápido, ou dor que acorda à noite: avaliação sem demora.",
            "Manda pra quem achou um carocinho no filho.",
        ],
        "cta": "Manda pra quem achou um carocinho no filho.",
        "legenda": (
            "Um caroço macio atrás do joelho da criança, em geral, é um cisto poplíteo, também chamado de cisto "
            "de Baker: uma bolsinha com líquido parecido com o líquido da articulação do joelho. Muitas vezes a "
            "família percebe por acaso, no banho ou ao trocar a roupa."
            "\n\n"
            "Na criança, costuma não doer e, em muitos casos, diminui ou some sozinho com o tempo, às vezes "
            "depois de meses ou anos. Num estudo que acompanhou esses cistos em crianças, 17 de 20 diminuíram "
            "ou sumiram (Akagi, 2013). Por isso, na maioria das vezes a conduta é acompanhar, sem operar. A "
            "consulta serve para confirmar que é mesmo um cisto e combinar o acompanhamento."
            "\n\n"
            "Sinais de alerta: caroço duro, vermelho, que cresce rápido, ou dor que acorda a criança à noite. "
            "Com esses sinais, avaliação sem demora. Os desenhos do vídeo são ilustrativos: não são exame nem "
            "teste para fazer em casa."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_var_sentar_w",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "pe_virado",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_var_sentar_w",
        "gancho": ["SENTAR EM W:", "PODE OU NÃO PODE?"],
        "tela": [
            "VAR",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "CHECANDO",
            "VALIDADO",
            "ANULADO",
            "AVALIAÇÃO",
            "MANCA",
            "DOR",
            "SÓ UMA PERNA",
            "DESENHO ILUSTRATIVO",
            "CHAMA O VAR",
        ],
        "roteiro": [
            "Chama o VAR! Criança que senta em W e troca de posição toda hora: pode?",
            "Validado: é comum, e não há prova de que estrague o quadril.",
            "Corrigir a posição o dia inteiro: precisa?",
            "Anulado: o osso do quadril vai girando sozinho com o crescimento.",
            "Só consegue sentar em W: deixa pra lá?",
            "Anulado: merece avaliação.",
            "Manca, sente dor, ou só uma perna vira para dentro?",
            "Avaliação também.",
            "Manda pra quem vive corrigindo esse jeito de sentar.",
        ],
        "cta": "Manda pra quem vive corrigindo esse jeito de sentar.",
        "legenda": (
            "Chama o VAR: sentar em W, pode ou não pode? Criança que senta em W (bumbum no chão, joelhos juntos "
            "na frente e os pés abertos para os lados) e troca de posição toda hora: pode. É uma posição comum "
            "na infância, porque dá uma base larga e firme para brincar com as mãos livres, e não há prova de "
            "que ela estrague o quadril."
            "\n\n"
            "Corrigir a posição o dia inteiro: não precisa. Muitas crianças sentam em W porque o osso da coxa "
            "nasce mais girado para dentro perto do quadril, e esse giro costuma diminuir sozinho com o "
            "crescimento, ao longo dos primeiros anos. Ficar tirando a criança do W o tempo todo não acelera "
            "isso. Oferecer outras posições na brincadeira, sem briga, já basta."
            "\n\n"
            "Quando merece avaliação com o ortopedista: a criança que só consegue sentar em W e não troca de "
            "posição, a que manca, sente dor ou tem só uma perna (ou um pé só) virando para dentro, e também "
            "quando o jeito de andar piora em vez de melhorar com o tempo. Os desenhos são ilustrativos: não "
            "são exame, diagnóstico nem teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    # ------------------------------------------------------------ lote de fim de ano (roteiro aprovado pelo Dr. em 16/12/2026)
    {
        "id": "cf_coxa_cresce_mais",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "discrepancia",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_coxa_cresce_mais",
        "gancho": ["QUEBROU A COXA:", "A PERNA CRESCE MAIS?"],
        "tela": [
            "?",
            "OSSO DA COXA",
            "MAIS SANGUE PARA A REGIÃO",
            "PLACA DE CRESCIMENTO",
            "PRIMEIRO ANO E MEIO",
            "COSTUMA SER PEQUENA",
            "MEDIR DE NOVO",
            "MESMO DEPOIS QUE O OSSO COLOU",
            "desenho ilustrativo",
        ],
        "roteiro": [
            "Criança que quebra o osso da coxa pode ficar com essa perna um pouco mais comprida. Por quê?",
            "Para colar a fratura, o corpo leva mais sangue para a região.",
            "E esse sangue a mais parece estimular também a placa de crescimento.",
            "A maior parte acontece no primeiro ano e meio.",
            "A diferença costuma ser pequena.",
            "Por isso se mede de novo, mesmo depois que o osso colou.",
            "Manda pra quem tem criança que já quebrou a perna.",
        ],
        "cta": "Manda pra quem tem criança que já quebrou a perna.",
        "legenda": (
            "Na criança, depois de uma fratura do osso da coxa (o fêmur), a perna que quebrou pode ficar um "
            "pouco mais comprida que a outra. Para colar a fratura, o corpo leva mais sangue para a região, e "
            "esse aumento de circulação parece estimular também a placa de crescimento do osso, que cresce um "
            "pouco mais por um tempo. A maior parte desse crescimento a mais acontece no primeiro ano e meio "
            "depois da fratura."
            "\n\n"
            "Na maioria das vezes, a diferença é pequena. Por isso as pernas são medidas de novo nas consultas "
            "de acompanhamento, mesmo depois que o osso já colou: o comprimento e o alinhamento são conferidos "
            "enquanto a criança cresce."
            "\n\n"
            "Vale levar a criança para reavaliação se ela passar a mancar, se a família notar uma perna maior "
            "que a outra, a bacia mais baixa de um lado ou um joelho dobrado quando ela fica em pé, ou se "
            "aparecer dor ou desvio na perna que quebrou. Os desenhos são ilustrativos: não são exame, medida "
            "nem teste caseiro."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_cameralenta_escorregador",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "fratura_crianca",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_cameralenta_escorregador",
        "gancho": ["ESCORREGADOR NO COLO:", "POR QUE QUEBRA A PERNA?"],
        "tela": [
            "CÂMERA LENTA",
            "1×",
            "0,25×",
            "PRENDEU",
            "TODO O PESO",
            "TORÇÃO NA CANELA",
            "SÓ O PESO DELA",
            "BRINQUEDO DA IDADE",
            "VOCÊ DO LADO",
            "DESENHO ILUSTRATIVO",
            "Fonte: Jennissen et al., 2018",
        ],
        "roteiro": [
            "Descer o escorregador com a criança no colo parece mais seguro. Em câmera lenta, olha o pé dela.",
            "O tênis encosta na lateral e prende.",
            "O adulto continua descendo, com todo o peso.",
            "A perninha torce, e o osso da canela pode quebrar.",
            "Sozinha, se o pé prende, quem empurra é só o peso dela.",
            "Melhor assim: ela desce sozinha, num brinquedo da idade dela, com você do lado.",
            "Manda pra quem leva criança ao parquinho.",
        ],
        "cta": "Manda pra quem leva criança ao parquinho.",
        "legenda": (
            "Descer o escorregador com a criança no colo parece o jeito mais seguro, mas é uma causa conhecida "
            "de fratura da perna em criança pequena. Na descida, o tênis encosta na lateral ou no piso do "
            "escorregador e prende. Sozinha, a criança simplesmente para. No colo, o adulto continua descendo "
            "com todo o peso dele, a perninha fica para trás e torce, e o osso da canela (a tíbia) pode "
            "quebrar. Num estudo de Jennissen e colegas (2018), descer no colo aparece como causa frequente "
            "dessa fratura, e a Academia Americana de Pediatria também alerta para esse risco."
            "\n\n"
            "Melhor assim: a criança desce sozinha, num brinquedo adequado à idade e ao tamanho dela, com "
            "você do lado. Se ela ainda não consegue descer sozinha, espere mais um pouco para esse brinquedo. "
            "Depois de uma descida assim, fique de olho se a criança não quer apoiar a perna, passa a mancar, "
            "chora ao ficar em pé ou sente dor num ponto da canela: na criança pequena, essa fratura pode não "
            "inchar nem deformar a perna. Com esses sinais, procure avaliação."
            "\n\n"
            "Fonte: Jennissen e colegas, 2018."
            "\n\n"
            "A câmera lenta e as figuras do vídeo são desenhos ilustrativos: não são exame nem retrato de "
            "paciente."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    {
        "id": "cf_tirou_gesso",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "gesso_placa",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_tirou_gesso",
        "gancho": ["TIROU O GESSO:", "CADÊ O MÚSCULO?"],
        "tela": [
            "FINA",
            "DURA",
            "DESCASCANDO",
            "?",
            "COSTUMA SER NORMAL",
            "MÚSCULO PARADO AFINA",
            "EM POUCAS SEMANAS",
            "ARTICULAÇÃO PARADA",
            "ENDURECE",
            "A PELE SE SOLTA",
            "COM O USO",
            "VOLTA AOS POUCOS",
            "NA CRIANÇA",
            "COSTUMA SER MAIS RÁPIDO",
            "NÃO ESFREGUE",
            "ÁGUA MORNA",
            "HIDRATANTE",
            "SINAIS DE ALERTA",
            "DOR QUE AUMENTA",
            "INCHAÇO FORTE",
            "PERNA VERMELHA",
            "E QUENTE",
            "PRONTO-SOCORRO NA HORA",
            "desenho ilustrativo",
        ],
        "roteiro": [
            "Tirou o gesso, e a perna está fina, dura e descascando. É normal?",
            "Costuma ser, sim. Músculo parado afina em poucas semanas.",
            "Articulação parada endurece. E a pele que ficou coberta se solta.",
            "Com o uso, o músculo volta aos poucos. Na criança, costuma ser mais rápido.",
            "Não esfregue a pele: água morna e hidratante.",
            "Dor que aumenta, inchaço forte ou perna vermelha e quente: vá ao pronto-socorro na hora.",
            "Manda pra quem está contando os dias para tirar o gesso.",
        ],
        "cta": "Manda pra quem está contando os dias para tirar o gesso.",
        "legenda": (
            "Tirou o gesso e a perna apareceu fina, dura e descascando? Costuma ser normal. O músculo que fica "
            "parado perde volume em poucas semanas, a articulação que ficou imobilizada endurece, e a pele que "
            "passou esse tempo coberta acumula camadas que se soltam. Com o uso, no dia a dia, o músculo volta "
            "aos poucos; na criança, costuma ser mais rápido."
            "\n\n"
            "Com a pele, vá com calma: não esfregue nem puxe as casquinhas. Lave com água morna e passe "
            "hidratante. Como e quando voltar às atividades é orientação de quem acompanha o caso."
            "\n\n"
            "Dor que aumenta em vez de melhorar, inchaço forte, ou perna vermelha e quente? "
            "Vá ao pronto-socorro na hora. Um sinal só já basta. "
            "Os desenhos são ilustrativos: não são exame nem diagnóstico."
            "\n\n"
            "Dr. Rafael Vargas · Médico ortopedista · CRM-SP 226103 · RQE 137901"
        ),
    },
    # frente nova (texto e desenho aprovados em 16/12/2026; vídeo aprovado em 27/12/2026)
    {
        "id": "cf_laudo_coluna",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "laudo_coluna",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_laudo_coluna",
        "gancho": [
            "LAUDO DE COLUNA:",
            "NEM TUDO EXPLICA A DOR"
        ],
        "tela": [
            "LAUDO (ESQUEMA)",
            "PROTRUSÃO",
            "ABAULAMENTO",
            "TAMBÉM EM QUEM NÃO TEM DOR",
            "LAUDO + HISTÓRIA + EXAME FÍSICO",
            "PRONTO-SOCORRO NA HORA",
            "URINAR OU EVACUAR",
            "ENTRE AS COXAS",
            "AS DUAS PERNAS",
            "DOR NO PEITO",
            "ACIDENTE GRAVE"
        ],
        "roteiro": [
            "Laudo de coluna com protrusão e abaulamento? A sua dor é real, mas nem tudo o que aparece no laudo explica essa dor.",
            "Esses achados também são comuns em quem não sente dor.",
            "Por isso, o laudo se lê junto com a sua história e o exame físico.",
            "Pronto-socorro na hora se, com a dor, mudar o jeito de urinar ou evacuar, adormecer entre as coxas, ou se as duas pernas ficarem fracas ou dormentes.",
            "Dor no peito junto, ou depois de um acidente grave: também.",
            "Manda pra quem se assustou com um laudo."
        ],
        "cta": "Manda pra quem se assustou com um laudo.",
        "legenda": "Laudo de coluna com \"protrusão\", \"abaulamento\" ou \"alterações degenerativas\" assusta. A sua dor é real, mas nem tudo o que aparece no laudo explica essa dor: esses achados também são comuns em quem não sente dor nas costas. Uma revisão de 33 estudos com pessoas sem dor estimou o abaulamento em 30% aos 20 anos e em 84% aos 80. Até os 50 anos, abaulamento e protrusão aparecem mais em quem tem dor; por isso é \"nem tudo\", e não \"nada\". O laudo se lê junto com a sua história e o exame físico.\n\nPronto-socorro na hora, se com a dor nas costas surgir ou piorar:\n• mudança para urinar ou evacuar: dificuldade, não sentir a vontade ou perder o controle\n• dormência entre as coxas, na região genital ou no ânus\n• dor, fraqueza ou dormência nas duas pernas\n• mudança na sensibilidade genital, na ereção, na ejaculação ou no orgasmo\n• fraqueza numa perna, forte ou piorando\n• febre, calafrio ou mal-estar\nE também: dor forte que começa de repente ou piora rápido, ou dor depois de um acidente grave. Um sinal só já basta. Dor no peito junto: chame o 192 ou vá ao pronto-socorro na hora.\n\nConsulta sem demora: dor nova nas costas em quem já teve câncer.\n\nMarque uma consulta: perda de peso sem motivo; dor que não alivia com repouso, piora à noite ou não melhora em algumas semanas.\n\nA coluna e o laudo do vídeo são esquemas: não são exame de paciente.\n\nManda pra quem se assustou com um laudo.\n\nFonte: Brinjikji e colaboradores, AJNR, 2015 (duas revisões). Contains public sector information licensed under the Open Government Licence v3.0.\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual."
    },
    # Lote de janeiro (05 a 18/01/2027): 14 roteiros aprovados pelo Rafael em 28/12/2026 ("aprovado").
    {
        "id": "cf_cameralenta_skate_punho",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "skate_punho",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_cameralenta_skate_punho",
        "gancho": [
            "CAIU DE SKATE:",
            "POR QUE QUEBRA O PUNHO?",
        ],
        "tela": [
            "CÂMERA LENTA",
            "DOR NÃO PASSA",
            "ENTORTOU",
            "INCHOU",
            "MUNHEQUEIRA RÍGIDA",
            "O BRAÇO ESTICA",
            "PESO DO CORPO",
            "PRONTO-SOCORRO",
        ],
        "roteiro": [
            "Queda de skate ou patins. Em câmera lenta, olha as mãos.",
            "Antes de pensar, o corpo estica o braço para se proteger.",
            "A palma bate no chão, e o punho dobra para trás.",
            "O peso do corpo passa por ali, e o osso perto da mão pode quebrar.",
            "A munhequeira rígida diminui bastante esse risco.",
            "O punho entortou, inchou, ou a dor não passa? Pronto-socorro.",
            "Manda pra quem ganhou skate ou patins no Natal.",
        ],
        "cta": "Manda pra quem ganhou skate ou patins no Natal.",
        "legenda": "Na queda de skate ou patins, o corpo estica o braço antes de a gente pensar. A palma bate no chão, o punho dobra para trás e o peso do corpo passa por ali: por isso o osso perto da mão é um dos que mais quebram.\n\nO que ajuda:\n• munhequeira rígida, do tamanho certo, junto com capacete, joelheira e cotoveleira\n• começar em lugar plano e sem carros\n• aprender a cair com um adulto ou instrutor por perto\n\nO estudo mais citado sobre munhequeira é com snowboard: quem usava teve 71% menos fraturas do punho. No skate e nos patins, a queda é parecida.\n\nPronto-socorro se o punho entortou, inchou ou a dor não passa; e na hora se a mão ficou fria, pálida ou dormente.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem ganhou skate ou patins no Natal.\n\nFonte: Russell e colaboradores, Clinical Journal of Sport Medicine, 2007.\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_artrose_exercicio",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "artrose_exercicio",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_artrose_exercicio",
        "gancho": [
            "ARTROSE NO JOELHO:",
            "EXERCÍCIO PIORA?",
        ],
        "tela": [
            "AOS POUCOS",
            "CARTILAGEM",
            "COMECE LEVE",
            "DOR",
            "INCHADO",
            "MUITO DOLORIDO",
            "MÚSCULO DA COXA",
            "PRONTO-SOCORRO NO MESMO DIA",
            "QUENTE",
            "TAREFAS DO DIA",
        ],
        "roteiro": [
            "Quem tem artrose no joelho deve parar de se mexer?",
            "Em geral, é o contrário. O exercício orientado costuma aliviar um pouco a dor e ajudar nas tarefas do dia.",
            "E os estudos não mostraram que ele prejudique a cartilagem.",
            "Músculo mais forte ajuda a proteger o joelho.",
            "Comece leve e aumente aos poucos, com orientação.",
            "Joelho inchado, quente e muito dolorido: pronto-socorro no mesmo dia.",
            "Manda pra quem parou de caminhar com medo do joelho.",
        ],
        "cta": "Manda pra quem parou de caminhar com medo do joelho.",
        "legenda": "Quem tem artrose no joelho costuma ouvir que precisa parar. Em geral, é o contrário: o exercício orientado costuma aliviar um pouco a dor e ajudar nas tarefas do dia. A melhora varia de pessoa para pessoa e, na média dos estudos, é leve.\n\nE a cartilagem? Os estudos disponíveis não mostraram prejuízo com exercício orientado, embora a qualidade deles seja baixa.\n\nComo começar:\n• leve, com aumento aos poucos\n• força para a coxa e o quadril, e uma atividade que você goste e consiga manter\n• um pouco de desconforto pode acontecer; dor que cresce a cada treino pede ajuste\n\nJoelho inchado, quente e muito dolorido: pronto-socorro no mesmo dia, porque pode ser infecção, mesmo sem febre. Com febre, mal-estar ou prótese nesse joelho, vá na hora.\n\nAvaliação antes de treinar: joelho muito inchado, travado ou que não aguenta o peso.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem parou de caminhar com medo do joelho.\n\nFonte: Lawford e colaboradores, Cochrane, 2024; Bricca e colaboradores, British Journal of Sports Medicine, 2019.\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_cameralenta_cotovelo_tenista",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "cotovelo_tenista",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_cameralenta_cotovelo_tenista",
        "gancho": [
            "COTOVELO DE TENISTA",
            "EM QUEM NUNCA JOGOU?",
        ],
        "tela": [
            "AJUSTAR AS TAREFAS",
            "AVALIAÇÃO",
            "COM O TEMPO",
            "CÂMERA LENTA",
            "DOR",
            "FORMIGOU",
            "INCHOU, ESQUENTOU",
            "LADO DE FORA DO COTOVELO",
            "MÚSCULOS",
            "PERDEU FORÇA",
        ],
        "roteiro": [
            "Cotovelo que dói ao segurar a xícara: o nome é de tenista, mas aparece também em quem nunca jogou tênis.",
            "Em câmera lenta: para a mão segurar firme, os músculos do antebraço puxam.",
            "Eles se prendem num ponto pequeno, do lado de fora do cotovelo.",
            "De tanto repetir, esse ponto dói.",
            "Costuma melhorar com o tempo, e ajustar as tarefas ajuda.",
            "Perdeu força, formigou, ou o cotovelo inchou e esquentou? Avaliação.",
            "Manda pra quem sente dor até para abrir um pote.",
        ],
        "cta": "Manda pra quem sente dor até para abrir um pote.",
        "legenda": "Dor do lado de fora do cotovelo ao segurar a xícara, torcer um pano ou abrir um pote: o nome é \"cotovelo de tenista\", mas aparece também em quem nunca jogou tênis.\n\nPara a mão segurar firme, os músculos do antebraço puxam. Eles se prendem num ponto pequeno do osso, e de tanto repetir esse ponto dói.\n\nCostuma melhorar com o tempo. O que ajuda no dia a dia:\n• pegar peso com a palma virada para cima e o cotovelo perto do corpo\n• dividir as tarefas repetidas e fazer pausas\n• exercício orientado para o antebraço\n\nAvaliação se perdeu força, formigou ou se o cotovelo inchou. Inchado, quente e muito dolorido: pronto-socorro no mesmo dia, porque pode ser infecção. Com febre, vá na hora.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem sente dor até para abrir um pote.\n\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_osteocondroma",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "osteocondroma",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_osteocondroma",
        "gancho": [
            "CAROÇO DURO NO OSSO:",
            "É TUMOR?",
        ],
        "tela": [
            "ACOMPANHAR",
            "AVALIAÇÃO SEM DEMORA",
            "BENIGNO",
            "CRESCE NO ADULTO",
            "CRESCE RÁPIDO",
            "DÓI",
            "EXAME",
            "GALHINHO DE OSSO",
            "PARAM JUNTOS",
            "PONTA DE CARTILAGEM",
            "TOQUE",
        ],
        "roteiro": [
            "Um caroço duro perto do joelho do seu filho. É tumor?",
            "Pode ser um osteocondroma: tumor, sim, mas benigno, e o mais comum entre os benignos do osso.",
            "É como um galhinho de osso, com a ponta de cartilagem.",
            "Costuma crescer junto com a criança e parar quando ela para.",
            "Muitos não doem e só precisam de acompanhamento.",
            "Se dói, cresce rápido, ou volta a crescer no adulto: avaliação sem demora.",
            "Pelo toque ninguém fecha o diagnóstico: precisa de exame.",
            "Manda pra quem achou um caroço e se assustou.",
        ],
        "cta": "Manda pra quem achou um caroço e se assustou.",
        "legenda": "Um caroço duro perto do joelho do seu filho assusta. Pode ser um osteocondroma: é tumor, sim, mas benigno, e o mais comum entre os benignos do osso.\n\nÉ como um galhinho de osso com a ponta de cartilagem. Costuma crescer junto com a criança e parar quando ela para. Muitos não doem e só precisam de acompanhamento.\n\nAvaliação sem demora se:\n• dói, principalmente à noite ou sem motivo\n• cresce rápido\n• volta a crescer no adulto\n• dá formigamento, fraqueza ou atrapalha o movimento\n\nPelo toque ninguém fecha o diagnóstico: nem todo caroço duro é osteocondroma, e por isso precisa de exame. Vários caroços na mesma criança, ou casos na família, também merecem consulta.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem achou um caroço e se assustou.\n\nFonte: Tepelenis e colaboradores, In Vivo, 2021.\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_var_metal_osso",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "metal_osso",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_var_metal_osso",
        "gancho": [
            "PLACA NO OSSO: APITA",
            "NO AEROPORTO?",
        ],
        "tela": [
            "AVISE O AGENTE ANTES",
            "CHAMA O VAR",
            "COM AVISO",
            "DADOS DO IMPLANTE",
            "DEPENDE",
            "GRANDE",
            "IDADE",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "LANCE 4",
            "LUGAR",
            "NEM SEMPRE",
            "PEQUENA",
            "SE INCOMODA",
            "VALIDADO",
        ],
        "roteiro": [
            "Chama o VAR! Placa e parafuso no osso: apita no aeroporto?",
            "Depende: peça pequena costuma passar. Prótese e placa grande apitam mais.",
            "Viajar com metal no osso: pode?",
            "Validado! Só avise o agente antes de passar.",
            "Ressonância com metal no osso: pode?",
            "Muitas vezes, sim. Mas avise sempre, e leve os dados do implante.",
            "Tirar o metal só por tirar: precisa?",
            "Nem sempre. Depende da idade, do lugar e se incomoda.",
            "Manda pra quem tem parafuso no corpo.",
        ],
        "cta": "Manda pra quem tem parafuso no corpo.",
        "legenda": "Placa, parafuso, haste ou prótese: o que muda na vida de quem tem metal no osso?\n\nAeroporto: depende do tamanho e do detector. Peça pequena costuma passar; prótese e placa grande apitam mais. Pode viajar: avise o agente antes de passar e conte com uma revista extra.\n\nRessonância: muitas vezes pode. Avise sempre, antes de marcar e de novo na hora do exame, e leve os dados do implante (nome, fabricante, data da cirurgia). Quem libera é a equipe do exame.\n\nTirar o metal: nem sempre precisa. Depende da idade, do lugar e se incomoda. Vermelhidão que aumenta, calor, secreção ou dor que só aumenta perto da cicatriz, com ou sem febre? Vá ao pronto-socorro na hora. Um sinal só já basta. Dor nova ou vermelhidão leve, sem esses sinais: avaliação logo.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem tem parafuso no corpo.\n\nFonte: Obremskey e colaboradores, Journal of Orthopaedic Trauma, 2007; Reis e colaboradores, Revista Brasileira de Ortopedia, 2024 (detectores de aeroporto).\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_osso_em_obra",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "osso_em_obra",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_osso_em_obra",
        "gancho": [
            "OSSO DE ADULTO",
            "AINDA SE RENOVA?",
        ],
        "tela": [
            "ALONGA UM OSSO",
            "COLA A FRATURA",
            "COM A IDADE",
            "ENTRA",
            "NA JUVENTUDE",
            "PERDE MASSA",
            "PÕEM OSSO NOVO",
            "REFORÇA",
            "RETIRAM O OSSO VELHO",
            "SAI",
        ],
        "roteiro": [
            "Osso de adulto parece pedra. Mas está vivo, e em obra o tempo todo.",
            "Umas células retiram o osso velho. Outras põem osso novo no lugar.",
            "Na juventude, entra mais do que sai. Com a idade, a conta costuma virar.",
            "Carga e movimento avisam onde reforçar. Parado, o osso perde massa.",
            "É essa capacidade de fazer osso novo que cola uma fratura e permite alongar um osso.",
            "Manda pra quem acha que osso não muda.",
        ],
        "cta": "Manda pra quem acha que osso não muda.",
        "legenda": "Osso de adulto parece pedra, mas está vivo e em obra o tempo todo. Umas células retiram o osso velho; outras põem osso novo no lugar.\n\nNa juventude, entra mais do que sai. Com a idade, a conta costuma virar. Carga e movimento avisam onde reforçar; parado por muito tempo, o osso perde massa.\n\nO que ajuda essa obra em qualquer idade:\n• atividade física com algum impacto ou força, do jeito que cabe para você\n• cálcio e proteína na comida, e vitamina D conforme a orientação do seu médico\n• não fumar\n\nÉ essa mesma capacidade de fazer osso novo que cola uma fratura e que permite alongar um osso, quando há indicação médica.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem acha que osso não muda.\n\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_fratura_exposta",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "fratura_exposta",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_fratura_exposta",
        "gancho": [
            "O OSSO ABRIU A PELE:",
            "O QUE FAZER ANTES?",
        ],
        "tela": [
            "192",
            "ANTIBIÓTICO CEDO",
            "LIMPEZA",
            "NADA DE COMER OU BEBER",
            "NÃO ENDIREITAR",
            "NÃO PÔR PARA DENTRO",
            "PANO LIMPO",
            "SAMU",
            "SEM EMPURRAR O OSSO",
            "SÓ UM FURINHO",
            "TAMBÉM É URGÊNCIA",
        ],
        "roteiro": [
            "O osso quebrou e abriu a pele. O que fazer até o socorro chegar?",
            "Ligue para o Samu: um, nove, dois.",
            "Se sangra muito, aperte com pano limpo, sem empurrar o osso.",
            "Cubra a ferida. Não tente pôr o osso para dentro, nem endireitar.",
            "Nada de comer ou beber: pode precisar de cirurgia.",
            "No hospital, antibiótico cedo e limpeza ajudam a evitar infecção no osso.",
            "Às vezes, a ferida é só um furinho. Também é urgência.",
            "Manda pra quem anda de moto.",
        ],
        "cta": "Manda pra quem anda de moto.",
        "legenda": "O osso quebrou e abriu a pele. Até o socorro chegar:\n1. Ligue para o Samu: 192.\n2. Se sangra muito, aperte com pano limpo, sem empurrar o osso.\n3. Cubra a ferida com pano limpo.\n4. Não tente pôr o osso para dentro nem endireitar. Deixe a perna ou o braço apoiado, como está.\n5. Nada de comer ou beber: pode precisar de cirurgia.\n\nNo acidente de moto, não tire o capacete de quem caiu e não mova a pessoa sem necessidade: pode haver lesão na coluna.\n\nNo hospital, antibiótico cedo e limpeza ajudam a evitar infecção no osso. Às vezes a ferida é só um furinho perto da fratura: também é urgência.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem anda de moto.\n\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_cameralenta_pe_no_raio",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "pe_no_raio",
        "familia": "pediatria",
        "so_instagram": False,
        "cena": "cf_cameralenta_pe_no_raio",
        "gancho": [
            "CARONA NA BICICLETA:",
            "OLHA O PÉ DA CRIANÇA",
        ],
        "tela": [
            "A PERNA RELAXA",
            "A RODA CONTINUA",
            "APOIO PARA OS PÉS",
            "CALCANHAR",
            "CÂMERA LENTA",
            "OSSO",
            "PELE",
            "POR DENTRO",
            "POR FORA",
            "PRONTO-SOCORRO",
            "PROTETOR NA RODA",
            "TÊNIS FECHADO",
        ],
        "roteiro": [
            "Criança na garupa da bicicleta. Em câmera lenta, olha o pezinho.",
            "Ela cansa, relaxa a perna, e o pé chega perto da roda.",
            "O raio prende o pé, e a roda continua girando.",
            "Machuca a pele e o calcanhar, e às vezes quebra o osso.",
            "A ferida costuma ser mais funda do que parece: pronto-socorro.",
            "Para evitar: cadeirinha com apoio para os pés, protetor na roda e tênis fechado.",
            "Manda pra quem leva criança na garupa.",
        ],
        "cta": "Manda pra quem leva criança na garupa.",
        "legenda": "Na garupa da bicicleta, a criança cansa, relaxa a perna, e o pé chega perto da roda. O raio prende o pé e a roda continua girando.\n\nMachuca a pele e o calcanhar, e às vezes quebra o osso. Numa série de 41 crianças com esse acidente, 8 tiveram fratura. E a ferida costuma ser mais funda do que parece por fora: por isso, pronto-socorro mesmo quando parece só um arranhão.\n\nPara evitar:\n• cadeirinha própria, com apoio e tira para os pés\n• protetor na roda\n• tênis fechado, nunca chinelo ou pé descalço\n• capacete na criança e em quem pedala\n\nSe o pé prendeu: pare na hora e não puxe à força. Solte ou gire a roda para trás com cuidado.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem leva criança na garupa.\n\nFonte: Agarwal e colaboradores, Journal of Orthopaedic Surgery, 2010.\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_infiltracao_corticoide",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "infiltracao_corticoide",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_infiltracao_corticoide",
        "gancho": [
            "INFILTRAÇÃO COM",
            "CORTICOIDE: ADIANTA?",
        ],
        "tela": [
            "1 ANO",
            "6 MESES",
            "ACALMA A INFLAMAÇÃO",
            "ALIVIA POR SEMANAS",
            "ALÍVIO",
            "CASO A CASO",
            "CORTICOIDE",
            "COTOVELO DE TENISTA",
            "INJEÇÃO SEM REMÉDIO",
            "JOELHO COM ARTROSE",
            "MAS TEM UM PORÉM",
            "NÃO REFAZ O TECIDO",
            "SEM CORTICOIDE",
        ],
        "roteiro": [
            "Infiltração com corticoide adianta? Pode aliviar por algumas semanas, mas no cotovelo de tenista tem um porém.",
            "O corticoide acalma a inflamação. Ele não refaz o tecido.",
            "No joelho com artrose, o alívio diminui com o tempo: aos seis meses, não se viu diferença.",
            "No cotovelo, ajuda no começo. Mas, em um ano, o resultado foi pior que o da injeção sem remédio.",
            "Por isso a escolha é conversada, caso a caso.",
            "Manda pra quem está pensando em infiltrar.",
        ],
        "cta": "Manda pra quem está pensando em infiltrar.",
        "legenda": "Infiltração com corticoide pode aliviar a dor por algumas semanas. Ela acalma a inflamação, mas não refaz o tecido.\n\nNo joelho com artrose, o alívio diminui com o tempo: aos seis meses, os estudos não viram diferença entre quem recebeu e quem não recebeu o corticoide.\n\nNo cotovelo de tenista tem um porém: ajuda no começo, mas em um ano o resultado foi pior que o da injeção sem remédio.\n\nIsso não quer dizer que nunca se infiltra. Quer dizer que a escolha é conversada, caso a caso. Vale perguntar:\n• o que se espera dela no meu caso, e por quanto tempo?\n• quais são os riscos? (conte se tem diabetes, se usa anticoagulante ou se teve infecção recente)\n• o que fazer junto, como exercício?\n\nOs gráficos do vídeo são esquemas: mostram o sentido do resultado, não os números.\n\nDepois de infiltrar, dor forte que só piora, calor, vermelhidão ou febre: pronto-socorro.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem está pensando em infiltrar.\n\nFonte: Jüni e colaboradores, Cochrane, 2015 (joelho); Coombes e colaboradores, JAMA, 2013 (cotovelo).\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_cameralenta_tornozelo",
        "formato": "camera_lenta",
        "serie": "Câmera lenta",
        "tema": "tornozelo",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_cameralenta_tornozelo",
        "gancho": [
            "VIROU O TORNOZELO:",
            "PRECISA DE RAIO-X?",
        ],
        "tela": [
            "1",
            "2",
            "3",
            "4",
            "CÂMERA LENTA",
            "DOR AO APERTAR O OSSO",
            "DORMENTE",
            "ESTICOU",
            "LIGAMENTO DE FORA",
            "MEIO DO PÉ",
            "NÃO DÁ QUATRO PASSOS",
            "PEDEM RAIO-X",
            "PRONTO-SOCORRO NA HORA",
            "PÉ FRIO",
            "QUEBROU",
            "ROMPEU",
            "TORNOZELO",
            "TORTO",
        ],
        "roteiro": [
            "Pisou em falso. Em câmera lenta: o pé vira para dentro, e o ligamento de fora estica.",
            "Pode só esticar, pode romper, e o osso também pode quebrar.",
            "Dois sinais pedem raio-X.",
            "Não conseguir dar quatro passos, nem mancando.",
            "Ou dor ao apertar o osso, no tornozelo ou no meio do pé.",
            "Tornozelo torto, pé frio ou dormente: pronto-socorro na hora.",
            "Manda pra quem vive virando o pé.",
        ],
        "cta": "Manda pra quem vive virando o pé.",
        "legenda": "Pisou em falso: o pé vira para dentro e o ligamento de fora estica. Pode só esticar, pode romper, e o osso também pode quebrar.\n\nDois sinais pedem raio-X no pronto-socorro:\n• não conseguir dar quatro passos, nem mancando\n• dor ao apertar o osso, no tornozelo ou no meio do pé\n\nEssa é uma versão simples da regra de Ottawa, que o médico aplica apertando pontos exatos. Ela quase não deixa fratura passar, mas não substitui o exame: em criança pequena, em quem já tinha pouca sensibilidade no pé antes da torção ou na dúvida, procure avaliação.\n\nPronto-socorro na hora: tornozelo torto, pé frio ou dormente, ou ferida aberta.\n\nVive virando o pé? Isso também merece consulta: treino de equilíbrio e força costuma ajudar.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem vive virando o pé.\n\nFonte: Bachmann e colaboradores, BMJ, 2003.\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_osteoporose_queda",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "osteoporose_queda",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_osteoporose_queda",
        "gancho": [
            "QUEDA BOBA E QUEBROU:",
            "É OSTEOPOROSE?",
        ],
        "tela": [
            "COLAR O OSSO",
            "DENSITOMETRIA",
            "EVITAR A PRÓXIMA QUEDA",
            "JÁ QUEBROU",
            "NUNCA QUEBROU",
            "NÃO DÓI",
            "OSSO NORMAL",
            "OSTEOPOROSE",
            "RISCO DE QUEBRAR DE NOVO",
            "SABER POR QUÊ",
        ],
        "roteiro": [
            "Depois dos cinquenta, caiu da própria altura e quebrou o punho? Pode ser um aviso.",
            "A osteoporose não dói. Muitas vezes, o primeiro sinal é a fratura.",
            "E quem já quebrou tem quase o dobro do risco de quebrar de novo.",
            "Por isso, colar o osso é só metade do caminho.",
            "A outra metade é investigar por que ele quebrou, e evitar a próxima queda.",
            "Pergunte ao seu médico sobre a densitometria.",
            "Manda pra quem já quebrou um osso numa queda boba.",
        ],
        "cta": "Manda pra quem já quebrou um osso numa queda boba.",
        "legenda": "Depois dos cinquenta, quebrar um osso numa queda da própria altura pode ser um aviso. A osteoporose não dói, e muitas vezes o primeiro sinal é a fratura: punho, coluna, ombro ou quadril.\n\nQuem já quebrou tem quase o dobro do risco de quebrar de novo. Por isso, colar o osso é só metade do caminho. A outra metade é investigar por que ele quebrou e evitar a próxima queda.\n\nLeve para a consulta:\n• como foi a queda e o que você já quebrou\n• os remédios que usa\n• se pai ou mãe quebrou o quadril\n• a pergunta: \"preciso de densitometria?\"\n\nNem toda fratura depois dos cinquenta é osteoporose, mas toda queda boba com fratura merece essa conversa.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem já quebrou um osso numa queda boba.\n\nFonte: Kanis e colaboradores, Osteoporosis International, 2023 (64 grupos estudados, 2,1 milhões de pessoas).\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_var_casa_segura",
        "formato": "chama_o_var",
        "serie": "Chama o VAR",
        "tema": "casa_segura",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_var_casa_segura",
        "gancho": [
            "CASA DOS SEUS PAIS:",
            "PODE OU NÃO PODE?",
        ],
        "tela": [
            "ANULADO",
            "CHAMA O VAR",
            "EQUILÍBRIO",
            "FORÇA",
            "LANCE 1",
            "LANCE 2",
            "LANCE 3",
            "LANCE 4",
            "LANCE 5",
            "VALIDADO",
        ],
        "roteiro": [
            "Chama o VAR! Tapete solto no corredor: pode?",
            "Anulado: é um tropeço esperando.",
            "Banheiro sem barra, para quem já caiu: pode?",
            "Anulado: barra no box e perto do vaso.",
            "Levantar de madrugada no escuro: pode?",
            "Anulado: luz no caminho.",
            "Chinelo frouxo: pode?",
            "Anulado: calçado firme, que prenda o calcanhar.",
            "Exercício de força e equilíbrio: pode?",
            "Validado! Com orientação.",
            "Manda pra quem tem pai ou mãe que já caiu.",
        ],
        "cta": "Manda pra quem tem pai ou mãe que já caiu.",
        "legenda": "Seu pai ou sua mãe já caiu? Olhe a casa com outros olhos:\n• tapete solto no corredor: tire ou prenda bem\n• banheiro: barra no box e perto do vaso, e piso que não escorregue\n• madrugada: luz no caminho da cama ao banheiro\n• chinelo frouxo: troque por calçado firme, que prenda o calcanhar\n• fio e objeto no chão: fora do caminho\n\nE uma coisa que pode: exercício de força e equilíbrio, com orientação.\n\nAjustar a casa reduz quedas em quem tem risco maior, como quem já caiu. Os itens do vídeo são exemplos: o que mudar depende da casa e da pessoa.\n\nQueda sem motivo claro, tontura ou remédio novo também entram na conversa com o médico. Desmaiou, bateu a cabeça ou não consegue levantar: Samu, 192.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem tem pai ou mãe que já caiu.\n\nFonte: Clemson e colaboradores, Cochrane, 2023.\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_perna_curta_coluna",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "perna_curta_coluna",
        "familia": "reconstrucao",
        "so_instagram": False,
        "cena": "cf_perna_curta_coluna",
        "gancho": [
            "UMA PERNA MAIS CURTA",
            "ENTORTA A COLUNA?",
        ],
        "tela": [
            "A BACIA",
            "A CURVA CONTINUA",
            "A CURVA SOME",
            "AS PERNAS",
            "AS VÉRTEBRAS GIRAM",
            "AVALIAÇÃO",
            "BACIA DESCE",
            "BACIA MAIS BAIXA",
            "COLUNA COMPENSA",
            "COM CALÇO",
            "DIFERENÇA PEQUENA É COMUM",
            "ESCOLIOSE",
            "MANCANDO",
            "SENTADO",
        ],
        "roteiro": [
            "Uma perna mais curta entorta a coluna?",
            "De pé, a bacia desce de um lado, e a coluna faz uma curva para equilibrar.",
            "Sentado, ou com um calço, essa curva costuma sumir.",
            "Na escoliose é diferente: a curva continua lá, e as vértebras giram.",
            "Por isso o exame também mede as pernas e olha a bacia.",
            "Diferença pequena é comum, e muita gente nem percebe.",
            "Criança mancando, ou com a bacia mais baixa de um lado: avaliação.",
            "Manda pra quem ouviu que tem a bacia torta.",
        ],
        "cta": "Manda pra quem ouviu que tem a bacia torta.",
        "legenda": "Uma perna mais curta entorta a coluna? De pé, a bacia desce do lado mais curto, e a coluna faz uma curva para equilibrar o corpo.\n\nSentado, ou com um calço embaixo do pé, essa curva costuma sumir. Na escoliose é diferente: a curva continua lá, e as vértebras giram. As duas coisas também podem aparecer juntas.\n\nPor isso o exame também mede as pernas e olha a bacia.\n\nDiferença pequena é comum, e muita gente nem percebe. Não coloque calço por conta própria: primeiro se mede, depois se decide.\n\nAvaliação se a criança manca, se a bacia fica mais baixa de um lado, se a barra da calça sobra sempre na mesma perna ou se as costas parecem tortas.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem ouviu que tem a bacia torta.\n\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
    {
        "id": "cf_prp_joelho",
        "formato": "como_funciona",
        "serie": "Como funciona",
        "tema": "prp_joelho",
        "familia": "regenerativa",
        "so_instagram": False,
        "cena": "cf_prp_joelho",
        "gancho": [
            "PRP NO JOELHO:",
            "O QUE ELE NÃO FAZ?",
        ],
        "tela": [
            "ADULTO COM ARTROSE",
            "ALÍVIO POR MESES",
            "CFM",
            "COMO COMPLEMENTO",
            "MAIS PLAQUETAS",
            "NÃO REFAZ CARTILAGEM",
            "NÃO SUBSTITUI EXERCÍCIO",
            "PODE DOER DEPOIS",
            "PODE NÃO FUNCIONAR",
            "POUCA OU NENHUMA",
            "SEU PRÓPRIO SANGUE",
        ],
        "roteiro": [
            "PRP no joelho: o que ele faz, e o que não faz?",
            "É uma parte do seu próprio sangue, com mais plaquetas, injetada na articulação.",
            "No adulto com artrose de joelho, o CFM permite como complemento do tratamento.",
            "Alguns estudos mostram alívio por alguns meses. Outros, pouca ou nenhuma diferença.",
            "Não há prova de que refaça a cartilagem, e não substitui o exercício.",
            "Pode doer depois da aplicação, e pode não funcionar.",
            "Manda pra quem ouviu falar de PRP e ficou na dúvida.",
        ],
        "cta": "Manda pra quem ouviu falar de PRP e ficou na dúvida.",
        "legenda": "PRP é uma parte do seu próprio sangue, com mais plaquetas, injetada na articulação.\n\nNo adulto com artrose de joelho, o CFM permite como complemento do tratamento.\n\nOs estudos não concordam: alguns mostram alívio por alguns meses; outros, pouca ou nenhuma diferença em relação à injeção sem remédio. Não há prova de que refaça a cartilagem, e não substitui o exercício.\n\nPode doer depois da aplicação, e pode não funcionar.\n\nAntes de decidir, pergunte:\n• qual é o grau da minha artrose, e o que já tentei?\n• o que se espera no meu caso, e por quanto tempo?\n• quanto custa, e o que acontece se não ajudar?\n\nDor forte que só piora, calor, vermelhidão ou febre depois da aplicação: pronto-socorro.\n\nDesenho esquemático: não é exame nem imagem de paciente.\n\nManda pra quem ouviu falar de PRP e ficou na dúvida.\n\nFonte: Bensa e colaboradores, American Journal of Sports Medicine, 2025 (resultado favorável); Auroux e colaboradores, Joint Bone Spine, 2025 (efeito fraco até seis meses).\nNarração com voz digital (IA).\nDr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901\nConteúdo educativo; não substitui avaliação individual.",
    },
]
