const controls = document.querySelector('#controls');
const copy = document.querySelector('#copy');
const statusLine = document.querySelector('#status');
const question = document.querySelector('#question');
const manual = document.querySelector('#manual');
const questions = {
  mine: '请按上面的太上老君精简版陪我改口播。先问我原稿和想拍给谁看，收到后找出观众最可能划走的一句，只改这一句，说说为什么。',
  case: '请按上面的太上老君精简版陪我改开头。假设我教摊主摆摊赚钱，快收摊了，一锅卤肉还没卖完。我该怎么开口？为什么？'
};
let promptText = '';
const choices = controls.querySelectorAll('.choice');
function choose(button) {
  for (const option of choices) option.setAttribute('aria-pressed', String(option === button));
  question.textContent = questions[button.dataset.mode];
  if (!copy.hidden) statusLine.textContent = '';
  manual.hidden = true;
}
for (const button of choices) button.addEventListener('click', () => choose(button));
choose(choices[0]);
controls.hidden = false;
fetch('start/lite.txt').then(response => {
  if (!response.ok) throw Error();
  return response.text();
}).then(text => {
  if (!text.startsWith('# 太上老君') || !text.includes('## 柳爷的思考与表达')) throw Error();
  promptText = text;
  copy.textContent = '复制精简版和第一问';
  copy.disabled = false;
}).catch(() => {
  copy.hidden = true;
  statusLine.textContent = '精简版没加载成功，请用下方下载链接。';
});
copy.addEventListener('click', async () => {
  const value = promptText + '\n\n---\n\n' + question.textContent;
  const selected = question.textContent;
  try {
    await navigator.clipboard.writeText(value);
    if (selected !== question.textContent) return;
    manual.hidden = true;
    statusLine.textContent = selected === questions.mine
      ? '已复制。在常用 AI 里新建对话，粘贴发送，再把原稿和想拍给谁看告诉它。'
      : '已复制。在常用 AI 里新建对话，粘贴发送，看看它怎么改卤肉摊的开头。';
  } catch {
    if (selected !== question.textContent) return;
    statusLine.textContent = '浏览器未允许自动复制。';
    manual.hidden = false;
    const area = manual.querySelector('textarea');
    area.value = value;
    area.focus();
    area.select();
  }
});
