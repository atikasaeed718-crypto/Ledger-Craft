let accentColor = '#0F172A';
let items = [{ description: 'Brand Identity & Web Architecture', qty: 1, rate: 450 }];
let lastQrLink = '';

const presetLogos = {
  apex: '<strong style="font-size:15px;color:#2563EB;">▲ APEX LABS</strong>',
  nova: '<strong style="font-size:15px;color:#059669;">◉ NOVA STUDIO</strong>',
  ledger: '<img src="/static/logo.jpg" style="height:44px;object-fit:contain;border-radius:6px;">'
};

function applyPresetLogo(k) {
  const b = document.getElementById('logoDisplayBox');
  b.innerHTML = presetLogos[k];
  b.style.display = 'inline-block';
  localStorage.setItem('lc_logo', presetLogos[k]);
}

function toggleStampBox() {
  const c = document.getElementById('paidStampToggle');
  c.checked = !c.checked;
  sync();
}

window.onload = () => {
  document.getElementById('issue_date').value = new Date().toISOString().split('T');
  document.getElementById('due_date').value = new Date(Date.now() + 14 * 86400000).toISOString().split('T');
  ['sender_name', 'sender_email', 'sender_address', 'payment_info', 'payment_link', 'signature_text', 'notes_text'].forEach(id => {
    const s = localStorage.getItem('lc_' + id);
    if (s && document.getElementById(id)) document.getElementById(id).value = s;
  });
  const sl = localStorage.getItem('lc_logo');
  if (sl) {
    const b = document.getElementById('logoDisplayBox');
    b.innerHTML = sl;
    b.style.display = 'inline-block';
  } else {
    applyPresetLogo('ledger');
  }
  refreshHistoryMenu();
  renderRows();
  sync();
};

document.getElementById('logoInput').addEventListener('change', function(e) {
  const f = e.target.files;
  if (!f) return;
  const r = new FileReader();
  r.onload = ev => {
    const h = `<img src="${ev.target.result}" style="max-height:44px;max-width:160px;object-fit:contain;">`;
    const b = document.getElementById('logoDisplayBox');
    b.innerHTML = h;
    b.style.display = 'inline-block';
    localStorage.setItem('lc_logo', h);
  };
  r.readAsDataURL(f);
});
function loadSampleData() {
  document.getElementById('sender_name').value = 'LedgerCraft Advisory & Design';
  document.getElementById('sender_email').value = 'accounts@ledgercraft.io';
  document.getElementById('sender_address').value = 'Lahore • Dubai • London';
  document.getElementById('client_name').value = 'Sarah Jenkins';
  document.getElementById('client_company').value = 'Northstar Digital Ltd.';
  document.getElementById('client_email').value = 'accounts@northstardigital.com';
  document.getElementById('invoice_number').value = 'INV-2026-09';
  document.getElementById('payment_info').value = 'IBAN: PK36SCBL0000001123456702';
  document.getElementById('payment_link').value = 'https://wise.com';
  document.getElementById('signature_text').value = 'Atika Saeed';
  document.getElementById('notes_text').value = 'Payment due within 14 days. Thank you for partnering with LedgerCraft.';
  applyPresetLogo('ledger');
  items = [
    { description: 'Brand Identity & Guidelines', qty: 1, rate: 550 },
    { description: 'Enterprise Web Interface', qty: 1, rate: 850 },
    { description: 'Implementation & QA', qty: 5, rate: 60 }
  ];
  renderRows();
  sync();
}

function renderRows() {
  document.getElementById('itemsContainer').innerHTML = items.map((it, i) => `
    <div class="item-row">
      <input value="${it.description}" oninput="updateItem(${i},'description',this.value)" placeholder="Deliverable description">
      <input type="number" min="1" value="${it.qty}" oninput="updateItem(${i},'qty',this.value)">
      <input type="number" min="0" value="${it.rate}" oninput="updateItem(${i},'rate',this.value)">
      <button onclick="removeRow(${i})" class="btn-del">✕</button>
    </div>
  `).join('');
}

function addRow() { items.push({ description: '', qty: 1, rate: 0 }); renderRows(); sync(); }
function removeRow(i) { if (items.length > 1) { items.splice(i, 1); renderRows(); sync(); } }
function updateItem(i, k, v) { items[i][k] = k === 'description' ? v : parseFloat(v) || 0; sync(); }
function setAccent(h) { accentColor = h; sync(); }

function splitDeposit() {
  items.forEach(i => {
    if (!i.description.includes('(50% Deposit)')) {
      i.description += ' (50% Deposit)';
      i.rate = +(i.rate * 0.5).toFixed(2);
    }
  });
  renderRows();
  sync();
}

async function updateLiveQR(link) {
  link = (link || '').trim();
  const img = document.getElementById('liveQrImg');
  if (!link) {
    img.style.display = 'none';
    document.getElementById('qrSub').innerText = 'Add link for live QR';
    return;
  }
  if (link === lastQrLink) return;
  lastQrLink = link;
  try {
    const r = await fetch('/qr-preview?link=' + encodeURIComponent(link));
    const d = await r.json();
    if (d.qr) {
      img.src = d.qr;
      img.style.display = 'block';
      document.getElementById('qrSub').innerText = 'Scan with phone';
    }
  } catch (e) {}
}

function sync() {
  ['sender_name', 'sender_email', 'sender_address', 'payment_info', 'payment_link', 'signature_text', 'notes_text'].forEach(id => {
    if (document.getElementById(id)) localStorage.setItem('lc_' + id, document.getElementById(id).value);
  });

  const c = document.getElementById('currency').value;
  document.getElementById('p_meta').innerText = `#${document.getElementById('invoice_number').value || 'INV-101'} • Issued ${document.getElementById('issue_date').value} • Due ${document.getElementById('due_date').value}`;
  document.getElementById('p_sender_name').innerText = document.getElementById('sender_name').value || 'Your Studio';
  document.getElementById('p_sender_email').innerText = document.getElementById('sender_email').value || 'accounts@yourstudio.com';
  document.getElementById('p_sender_address').innerText = document.getElementById('sender_address').value;

  document.getElementById('p_client_name').innerText = document.getElementById('client_name').value || 'Client Name';
  document.getElementById('p_client_company').innerText = document.getElementById('client_company').value;
  document.getElementById('p_client_email').innerText = document.getElementById('client_email').value;

  document.getElementById('p_payment_info').innerText = document.getElementById('payment_info').value || 'Enter bank or wallet details on the left';
  document.getElementById('p_payment_link').innerText = document.getElementById('payment_link').value;
  document.getElementById('p_notes').innerText = document.getElementById('notes_text').value || 'Thank you for your business.';

  const sig = document.getElementById('signature_text').value.trim();
  document.getElementById('p_sig_wrap').style.display = sig ? 'block' : 'none';
  document.getElementById('p_sig').innerText = sig;
  document.getElementById('paidStamp').style.display = document.getElementById('paidStampToggle').checked ? 'inline-block' : 'none';

  const sh = document.getElementById('previewSheet');
  const hd = document.getElementById('previewHeader');
  const ti = document.getElementById('p_title');
  sh.style.borderTopColor = accentColor;
  sh.style.setProperty('--accent', accentColor);
  sh.className = 'a4-sheet';

  const tpl = document.getElementById('template').value;
  if (tpl === 'sidebar') sh.classList.add('tpl-sidebar');
  if (tpl === 'editorial') sh.classList.add('tpl-editorial');

  if (tpl === 'executive') {
    hd.style.backgroundColor = accentColor;
    hd.style.color = '#fff';
    ti.style.color = '#fff';
  } else {
    hd.style.backgroundColor = '#fff';
    hd.style.color = '#0f172a';
    ti.style.color = accentColor;
  }

  let sub = 0;
  document.getElementById('p_items').innerHTML = items.map(i => {
    const lt = i.qty * i.rate;
    sub += lt;
    return `<tr><td>${i.description || 'Deliverable'}</td><td class="right">${i.qty}</td><td class="right">${c} ${i.rate.toFixed(2)}</td><td class="right strong">${c} ${lt.toFixed(2)}</td></tr>`;
  }).join('');

  const discAmt = sub * ((parseFloat(document.getElementById('discount').value) || 0) / 100);
  const ad = sub - discAmt;
  const tx = ad * ((parseFloat(document.getElementById('tax').value) || 0) / 100);
  const fm = document.getElementById('fee_mode').value;
  const fe = (ad + tx) * (fm === 'upwork' ? 0.1 : (fm === 'fiverr' ? 0.2 : 0));

  document.getElementById('p_subtotal').innerText = `${c} ${sub.toFixed(2)}`;
  document.getElementById('p_disc_row').style.display = discAmt > 0 ? 'block' : 'none';
  document.getElementById('p_disc').innerText = `-${c} ${discAmt.toFixed(2)}`;
  document.getElementById('p_tax_row').style.display = tx > 0 ? 'block' : 'none';
  document.getElementById('p_tax').innerText = `+${c} ${tx.toFixed(2)}`;
  document.getElementById('p_fee_row').style.display = fe > 0 ? 'block' : 'none';
  document.getElementById('p_fee').innerText = `${c} ${fe.toFixed(2)}`;
  document.getElementById('p_total').innerText = `${c} ${(ad + tx + fe).toFixed(2)}`;
  document.getElementById('p_total_label').style.color = accentColor;

  updateLiveQR(document.getElementById('payment_link').value);
}
function showToast(msg) {
  const ex = document.querySelector('.toast-msg');
  if (ex) ex.remove();
  const el = document.createElement('div');
  el.className = 'toast-msg';
  el.innerText = msg;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

function toggleDarkMode() {
  document.body.classList.toggle('dark-mode');
  const d = document.body.classList.contains('dark-mode');
  document.getElementById('darkBtn').innerText = d ? '☀️' : '🌙';
  localStorage.setItem('lc_dark', d ? '1' : '0');
}

function incrementInvoice() {
  const inp = document.getElementById('invoice_number');
  const m = inp.value.match(/^(.*?)(\d+)$/);
  inp.value = m ? m + String(parseInt(m, 10) + 1).padStart(m.length, '0') : inp.value + '-2';
  sync();
  showToast('Updated to ' + inp.value);
}

function copyClientMessage() {
  const client = document.getElementById('client_name').value || 'there';
  const inv = document.getElementById('invoice_number').value || 'INV-101';
  const total = document.getElementById('p_total').innerText;
  const due = document.getElementById('due_date').value;
  const link = document.getElementById('payment_link').value.trim();
  const payNote = link ? ` You can pay instantly via the QR code on the PDF or at ${link}` : '';
  const msg = `Hi ${client}, please find attached Invoice #${inv} for ${total}, due on ${due}.${payNote} Thank you!`;
  navigator.clipboard.writeText(msg).then(() => showToast('✓ Client message copied to clipboard!'));
}

function saveToHistory(payload) {
  let hist = JSON.parse(localStorage.getItem('lc_history') || '[]').filter(h => h.invoice_number !== payload.invoice_number);
  hist.unshift(payload);
  localStorage.setItem('lc_history', JSON.stringify(hist.slice(0, 10)));
  refreshHistoryMenu();
}

function refreshHistoryMenu() {
  const sel = document.getElementById('historySelect');
  if (!sel) return;
  const hist = JSON.parse(localStorage.getItem('lc_history') || '[]');
  sel.innerHTML = '<option value="">-- Load Past Invoice --</option>' + hist.map((h, i) => `<option value="${i}">${h.invoice_number} — ${h.client_name || 'Client'}</option>`).join('');
}

function loadFromHistory(idx) {
  if (idx === '') return;
  const h = JSON.parse(localStorage.getItem('lc_history') || '[]')[idx];
  if (!h) return;
  ['sender_name', 'sender_email', 'sender_address', 'client_name', 'client_company', 'client_email', 'invoice_number', 'currency', 'issue_date', 'due_date', 'discount', 'tax', 'fee_mode', 'payment_info', 'payment_link', 'notes'].forEach(k => {
    const el = document.getElementById(k === 'notes' ? 'notes_text' : k);
    if (el) el.value = h[k] ?? '';
  });
  items = h.items || items;
  renderRows();
  sync();
}

async function downloadPDF() {
  const btn = document.getElementById('downloadBtn');
  btn.innerText = 'Exporting...';
  const payload = {
    sender_name: document.getElementById('sender_name').value, sender_email: document.getElementById('sender_email').value, sender_address: document.getElementById('sender_address').value,
    client_name: document.getElementById('client_name').value, client_company: document.getElementById('client_company').value, client_email: document.getElementById('client_email').value,
    invoice_number: document.getElementById('invoice_number').value, currency: document.getElementById('currency').value, issue_date: document.getElementById('issue_date').value,
    due_date: document.getElementById('due_date').value, discount: parseFloat(document.getElementById('discount').value) || 0, tax: parseFloat(document.getElementById('tax').value) || 0,
    fee_mode: document.getElementById('fee_mode').value, payment_info: document.getElementById('payment_info').value, payment_link: document.getElementById('payment_link').value,
    notes: document.getElementById('notes_text').value, template: document.getElementById('template').value, accent_color: accentColor, items: items
  };
  try {
    const res = await fetch('/generate-pdf', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    const blob = await res.blob();
    const a = document.createElement('a');
    a.href = window.URL.createObjectURL(blob);
    a.download = `${payload.invoice_number || 'invoice'}.pdf`;
    saveToHistory(payload);
    a.click();
  } catch (e) {
    alert('Make sure python app.py is running');
  } finally {
    btn.innerText = 'Export PDF';
  }
}

if (localStorage.getItem('lc_dark') === '1') {
  document.body.classList.add('dark-mode');
  const btn = document.getElementById('darkBtn');
  if (btn) btn.innerText = '☀️';
}
function clearForNewClient() {
  ['client_name', 'client_company', 'client_email'].forEach(id => {
    document.getElementById(id).value = '';
  });
  document.getElementById('paidStampToggle').checked = false;
  document.getElementById('discount').value = 0;
  document.getElementById('tax').value = 0;
  items = [{ description: '', qty: 1, rate: 0 }];
  incrementInvoice();
  renderRows();
  sync();
  showToast('Ready for new client!');
}
document.getElementById('issue_date').value = new Date().toISOString().split('T')[0];
document.getElementById('due_date').value = new Date(Date.now() + 14 * 86400000).toISOString().split('T')[0];
function saveCurrentClient() {
  const name = document.getElementById('client_name').value.trim();
  if (!name) { showToast('Enter a client name first!'); return; }
  const client = {
    name: name,
    company: document.getElementById('client_company').value.trim(),
    email: document.getElementById('client_email').value.trim()
  };
  let list = JSON.parse(localStorage.getItem('lc_clients') || '[]').filter(c => c.name !== name);
  list.unshift(client);
  localStorage.setItem('lc_clients', JSON.stringify(list));
  refreshClientsMenu();
  showToast('✓ Saved client: ' + name);
}

function refreshClientsMenu() {
  const sel = document.getElementById('savedClientsSelect');
  if (!sel) return;
  const list = JSON.parse(localStorage.getItem('lc_clients') || '[]');
  sel.innerHTML = '<option value="">-- Pick Saved Client --</option>' + list.map((c, i) => `<option value="${i}">${c.name}${c.company ? ' (' + c.company + ')' : ''}</option>`).join('');
}

function pickSavedClient(idx) {
  if (idx === '') return;
  const c = JSON.parse(localStorage.getItem('lc_clients') || '[]')[idx];
  if (!c) return;
  document.getElementById('client_name').value = c.name;
  document.getElementById('client_company').value = c.company;
  document.getElementById('client_email').value = c.email;
  sync();
}

function updateTotalBilled() {
  const badge = document.getElementById('totalBilledBadge');
  if (!badge) return;
  const hist = JSON.parse(localStorage.getItem('lc_history') || '[]');
  const sum = hist.reduce((acc, inv) => {
    const sub = (inv.items || []).reduce((s, it) => s + (it.qty * it.rate), 0);
    return acc + sub;
  }, 0);
  badge.innerText = 'Billed: ' + sum.toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 });
}

