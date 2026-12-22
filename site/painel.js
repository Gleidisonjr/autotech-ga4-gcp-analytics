'use strict';
const $ = id => document.getElementById(id);
const num = (v, casas = 0) => v.toLocaleString('pt-BR', {minimumFractionDigits: casas, maximumFractionDigits: casas});
const brl = v => 'R$\u00a0' + (Math.abs(v) >= 1e6 ? num(v / 1e6, 1) + ' mi' : Math.abs(v) >= 1e4 ? num(v / 1e3, 0) + ' mil' : num(v));
const pct = v => num(v * 100, v < .1 ? 1 : 0) + '%';
const MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
const mesCurto = m => MESES[+m.slice(5) - 1] + '/' + m.slice(2, 4);
const trimestreDe = m => `${m.slice(0, 4)} T${Math.ceil(+m.slice(5) / 3)}`;
const rotuloTri = t => `${t.slice(6)}º tri. de ${t.slice(0, 4)}`;
const PAGOS = ['Google Ads', 'LinkedIn Ads', 'Meta Ads'];
const MODELOS = {
  primeiro_toque: ['primeira visita', 'Todo o crédito vai para o canal que trouxe a pessoa ao site pela primeira vez.'],
  linear: ['crédito dividido', 'O crédito é dividido por igual entre todas as visitas antes do cadastro, por isso aparecem frações.'],
  ultimo_nao_direto: ['último clique', 'Todo o crédito vai para o canal da última visita antes do cadastro. Acesso direto só leva o crédito se não houve outro canal.'],
};
const SEGMENTOS = {fleet: 'Frotas', dealership: 'Concessionárias', insurance: 'Seguradoras'};
const PORTES = [['smb', 'Pequenas'], ['mid', 'Médias'], ['enterprise', 'Grandes']];

let D;
const filtro = {tri: '', modelo: 'ultimo_nao_direto'};
const noTri = l => !filtro.tri || l[0] === filtro.tri;
const somaCol = (linhas, i) => linhas.reduce((s, l) => s + l[i], 0);

function estrada() {
  const f = D.funil.filter(noTri), t = [1, 2, 3, 4, 5, 6].map(i => somaCol(f, i));
  const nomes = ['Sessões no site', 'Sessões engajadas', 'Formulários iniciados', 'Leads no CRM', 'Demonstrações', 'Contratos'];
  $('estrada').innerHTML = t.map((v, i) => `<li class="etapa"><div class="placa"><span>${nomes[i]}</span><b>${num(v)}</b></div></li>` +
    (i < 5 ? `<li class="passa" aria-label="${pct(t[i + 1] / (v || 1))} seguem para a próxima etapa"><i><b>${pct(t[i + 1] / (v || 1))}</b></i></li>` : '')).join('');
  $('nota-funil').textContent = 'Os losangos mostram quanto de cada etapa segue para a próxima. Demonstrações e contratos contam pelo período em que o lead entrou' +
    (filtro.tri === D.funil.at(-1)[0] || !filtro.tri ? '; os leads mais recentes ainda estão em negociação.' : '.');
}

function canais() {
  const linhas = new Map();
  const pega = c => linhas.get(c) || linhas.set(c, {canal: c, sessoes: 0, custo: 0, leads: 0, contratos: 0, valor: 0, base: 0}).get(c);
  for (const l of D.canais.filter(noTri)) { const c = pega(l[1]); c.sessoes += l[2]; c.custo += l[3]; }
  for (const l of D.atribuicao.filter(noTri)) {
    const c = pega(l[2]);
    if (l[1] === filtro.modelo) { c.leads += l[3]; c.contratos += l[4]; c.valor += l[5]; }
    if (l[1] === 'primeiro_toque') c.base += l[4];
  }
  const lista = [...linhas.values()].sort((a, b) => b.contratos - a.contratos || b.leads - a.leads), max = Math.max(...lista.map(c => c.contratos), 1);
  const casas = filtro.modelo === 'linear' ? 1 : 0, comparar = filtro.modelo !== 'primeiro_toque';
  const muda = c => { const d = c.contratos - c.base; return Math.abs(d) < .05 ? '<span class="igual">igual</span>' : `<span class="${d > 0 ? 'sobe' : 'desce'}">${d > 0 ? '+' : '−'}${num(Math.abs(d), casas)}</span>`; };
  const t = $('tabela-canais');
  t.tHead.innerHTML = `<tr><th>Canal</th><th class="esconde">Sessões</th><th class="esconde">Custo de mídia</th><th class="esconde">Leads</th><th class="com-barra">Contratos</th>
    ${comparar ? '<th>Mudança</th>' : ''}<th class="esconde">Valor contratado</th><th>Custo por contrato</th></tr>`;
  t.tBodies[0].innerHTML = lista.map(c => `<tr><td>${c.canal}${PAGOS.includes(c.canal) ? '<span class="pago">pago</span>' : ''}</td><td class="esconde">${num(c.sessoes)}</td><td class="esconde">${c.custo ? brl(c.custo) : ''}</td>
    <td class="esconde">${num(c.leads, casas)}</td><td class="com-barra"><div><i style="width:calc((100% - 4em) * ${c.contratos / max})"></i><span>${num(c.contratos, casas)}</span></div></td>
    ${comparar ? `<td>${muda(c)}</td>` : ''}<td class="esconde">${c.valor ? brl(c.valor) : ''}</td><td>${c.custo ? (c.contratos >= .05 ? brl(c.custo / c.contratos) : 'sem contrato') : ''}</td></tr>`).join('');
  const tot = k => somaCol(lista.map(c => [c[k]]), 0);
  t.tFoot.innerHTML = `<tr><td>Total</td><td class="esconde">${num(tot('sessoes'))}</td><td class="esconde">${brl(tot('custo'))}</td><td class="esconde">${num(tot('leads'))}</td>
    <td class="com-barra"><div><span>${num(tot('contratos'))}</span></div></td>${comparar ? '<td></td>' : ''}<td class="esconde">${brl(tot('valor'))}</td><td>${tot('contratos') ? brl(tot('custo') / tot('contratos')) : ''}</td></tr>`;

  const troca = D.troca_de_canal.filter(noTri), parte = somaCol(troca, 1) / (somaCol(troca, 2) || 1);
  $('frase-credito').innerHTML = `Em <b>${pct(parte)} dos leads</b>, o canal da primeira visita não é o mesmo da última. Troque a regra no filtro e veja o ranking mudar: o total de contratos nunca muda, só quem recebe o crédito.`;
  $('nota-modelo').textContent = `Regra atual, ${MODELOS[filtro.modelo][0]}: ${MODELOS[filtro.modelo][1]}${filtro.modelo === 'primeiro_toque' ? '' : ' A coluna Mudança compara os contratos com a regra da primeira visita.'} O custo por contrato considera só o gasto com mídia dos canais pagos.`;
}

function jornada() {
  const porN = new Map();
  for (const l of D.jornada.filter(noTri)) porN.set(l[1], (porN.get(l[1]) || 0) + l[2]);
  const total = [...porN.values()].reduce((a, b) => a + b, 0) || 1, max = Math.max(...porN.values(), 1);
  $('jornada').innerHTML = [...porN].sort((a, b) => a[0] - b[0]).map(([n, v]) => `<div class="barra"><span>${n} ${n === 1 ? 'visita' : 'visitas'}</span><div><i style="width:calc((100% - 150px) * ${v / max})"></i><b>${num(v)} leads</b><small>${pct(v / total)}</small></div></div>`).join('');
  const umaSo = (porN.get(1) || 0) / total;
  $('frase-jornada').innerHTML = `<b>${pct(1 - umaSo)} dos leads</b> voltaram ao site pelo menos uma vez antes de preencher o formulário. Por isso o canal da primeira visita e o do cadastro costumam ser diferentes.`;
  const tempo = new Map(D.tempo.filter(l => l[0] === filtro.tri).map(l => [l[1], l]));
  $('distancias').innerHTML = '<h3>Do cadastro ao contrato, por porte da empresa</h3>' + PORTES.map(([k, nome]) => {
    const l = tempo.get(k);
    return l ? `<div><span>${nome}</span><b>${num(l[4])}<small>dias</small></b></div><p>${num(l[2])} ${l[2] === 1 ? 'contrato' : 'contratos'}, metade entre ${num(l[3])} e ${num(l[5])} dias</p>`
      : `<div><span>${nome}</span><b><small>sem contratos</small></b></div>`;
  }).join('');
}

function minis() {
  const series = [['Sessões', 1, num], ['Leads', 3, num], ['Contratos assinados', 4, num]];
  $('minis').innerHTML = series.map(([nome, col, f], k) => {
    const L = 360, A = 150, base = A - 20, max = Math.max(...D.mensal.map(m => m[col])), passo = L / D.mensal.length, w = passo * .72;
    const doTri = D.mensal.filter(m => !filtro.tri || trimestreDe(m[0]) === filtro.tri);
    const barras = D.mensal.map((m, i) => {
      const h = Math.max(1, m[col] / max * (base - 22)), ativo = !filtro.tri || trimestreDe(m[0]) === filtro.tri;
      return `<g tabindex="0" data-k="${k}" data-t="${mesCurto(m[0])}: ${f(m[col])}" aria-label="${mesCurto(m[0])}: ${f(m[col])}"><rect x="${i * passo}" y="0" width="${passo}" height="${base}" fill="transparent"/>
        <rect x="${i * passo + (passo - w) / 2}" y="${base - h}" width="${w}" height="${h}" rx="2" fill="${ativo ? 'var(--verde)' : 'var(--apagado)'}"/></g>` +
        (i % 3 === 0 ? `<text x="${i * passo + passo / 2}" y="${A - 4}" text-anchor="middle">${mesCurto(m[0])}</text>` : '');
    }).join('');
    return `<div class="mini"><h3>${nome}</h3><p id="mini-${k}" data-padrao="${f(somaCol(doTri, col))} no período escolhido">${f(somaCol(doTri, col))} no período escolhido</p>
      <svg viewBox="0 0 ${L} ${A}" role="img" aria-label="${nome} por mês"><line x1="0" x2="${L}" y1="${base}" y2="${base}" stroke="#1c1f24" stroke-width="1.5"/>${barras}</svg></div>`;
  }).join('');
}

function segmentos() {
  const s = new Map();
  for (const l of D.segmentos.filter(noTri)) { const x = s.get(l[1]) || s.set(l[1], [0, 0, 0, 0]).get(l[1]); for (let i = 0; i < 4; i++) x[i] += l[i + 2]; }
  const t = $('tabela-segmentos');
  t.tHead.innerHTML = '<tr><th>Cliente</th><th>Leads</th><th class="esconde">Demonstrações</th><th>Contratos</th><th>Lead que vira contrato</th><th class="esconde">Valor contratado</th></tr>';
  t.tBodies[0].innerHTML = [...s].sort((a, b) => b[1][3] - a[1][3]).map(([k, v]) => `<tr><td>${SEGMENTOS[k] || k}</td><td>${num(v[0])}</td><td class="esconde">${num(v[1])}</td><td>${num(v[2])}</td><td>${pct(v[2] / (v[0] || 1))}</td><td class="esconde">${brl(v[3])}</td></tr>`).join('');
}

function atualiza() {
  document.querySelectorAll('#filtros [data-chave]').forEach(b => b.setAttribute('aria-pressed', filtro[b.dataset.chave] === b.dataset.v));
  const p = new URLSearchParams();
  if (filtro.tri) p.set('periodo', filtro.tri.replace(' ', ''));
  if (filtro.modelo !== 'ultimo_nao_direto') p.set('credito', filtro.modelo);
  history.replaceState(null, '', (p.size ? '?' + p : location.pathname) + location.hash);
  estrada(); canais(); jornada(); minis(); segmentos();
}

fetch('dados.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(dados => {
  D = dados;
  const tris = D.funil.map(l => l[0]), q = D.qualidade, p = new URLSearchParams(location.search);
  const pedido = (p.get('periodo') || '').replace(/^(\d{4})(T\d)$/, '$1 $2');
  if (tris.includes(pedido)) filtro.tri = pedido;
  if (MODELOS[p.get('credito')]) filtro.modelo = p.get('credito');
  $('f-tri').innerHTML = [['', 'Ano todo'], ...tris.map(t => [t, `${t.slice(6)}º tri. ${t.slice(2, 4)}`])].map(([v, r]) => `<button type="button" data-chave="tri" data-v="${v}" aria-pressed="false">${r}</button>`).join('');
  const sess = somaCol(D.funil, 1), contratos = somaCol(D.funil, 6);
  $('ab-p').innerHTML = `Em um ano, <b>${num(sess)} visitas</b> ao site de uma empresa fictícia de tecnologia para frotas viraram <b>${num(contratos)} contratos</b>. Este painel mostra em que ponto do caminho as pessoas saem e qual canal trouxe quem chegou ao fim.`;
  $('fora').innerHTML = [
    [q.duplicados_removidos, 'eventos duplicados removidos'], [q.eventos_de_trafego_interno, 'eventos do ambiente de testes ignorados'],
    [q.eventos_sem_sessao, 'eventos sem sessão, de quem recusou cookies'], [q.sessoes_anonimas_ligadas_a_pessoas, 'visitas anônimas ligadas ao lead que a pessoa virou depois'],
  ].map(([v, r]) => `<div><dd>${num(v)}</dd><dt>${r}</dt></div>`).join('');
  $('p-dbt').textContent = `São ${D.modelos_dbt} modelos e ${D.testes_dbt} testes no dbt: montam sessões, ligam visitas anônimas à pessoa do CRM e conferem cada total com a origem.`;

  $('filtros').addEventListener('submit', e => e.preventDefault());
  $('filtros').addEventListener('click', e => { const b = e.target.closest('[data-chave]'); if (b) { filtro[b.dataset.chave] = b.dataset.v; atualiza(); } });
  const dica = e => { const g = e.target.closest?.('g[data-t]'); if (g) $('mini-' + g.dataset.k).textContent = g.dataset.t; };
  const volta = e => { const g = e.target.closest?.('g[data-t]'); if (g) { const el = $('mini-' + g.dataset.k); el.textContent = el.dataset.padrao; } };
  ['pointerover', 'focusin', 'pointerdown'].forEach(t => $('minis').addEventListener(t, dica));
  ['pointerout', 'focusout'].forEach(t => $('minis').addEventListener(t, volta));
  atualiza();
}).catch(erro => {
  console.error(erro);
  $('ab-p').textContent = 'Os dados não carregaram. Verifique a conexão e recarregue a página.';
});
