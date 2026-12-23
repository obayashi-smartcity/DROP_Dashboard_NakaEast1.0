const postingAccountElements = {
  period: document.getElementById("period"),
  userCount: document.getElementById("posting-user-count"),
  postCount: document.getElementById("posting-count"),
  list: document.getElementById("posting-account-list"),
  listCount: document.getElementById("posting-account-list-count"),
  generatedAt: document.getElementById("generated-at"),
  message: document.getElementById("load-message"),
};

const postingAccountNumberFormat = new Intl.NumberFormat("ja-JP");
const postingAccountDateFormat = new Intl.DateTimeFormat("ja-JP", {
  timeZone: "Asia/Tokyo",
  year: "numeric",
  month: "short",
  day: "numeric",
});

function renderPostingAccounts(users, drops) {
  const usersById = new Map(users.map((user) => [user.account_id, user]));
  const postingUsersById = new Map();
  drops.forEach((drop) => {
    const user = usersById.get(drop.account_id);
    const postingUser = postingUsersById.get(drop.account_id) || {
      account_id: drop.account_id,
      nickname: user?.nickname || drop.nickname,
      age_group: user?.age_group || "",
      gender: user?.gender || "",
      postCount: 0,
    };
    postingUser.postCount += 1;
    postingUsersById.set(drop.account_id, postingUser);
  });
  const postingUsers = [...postingUsersById.values()]
    .sort((left, right) => right.postCount - left.postCount || (left.nickname || "").localeCompare(right.nickname || "", "ja"));

  postingAccountElements.userCount.textContent = postingAccountNumberFormat.format(postingUsers.length);
  postingAccountElements.postCount.textContent = postingAccountNumberFormat.format(drops.length);
  postingAccountElements.listCount.textContent = `${postingAccountNumberFormat.format(postingUsers.length)}人`;
  if (!postingUsers.length) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.className = "empty-state";
    cell.colSpan = 4;
    cell.textContent = "対象期間の投稿アカウントはいません";
    row.append(cell);
    postingAccountElements.list.replaceChildren(row);
    return;
  }

  const fragment = document.createDocumentFragment();
  postingUsers.forEach((user) => {
    const row = document.createElement("tr");
    const name = document.createElement("td");
    name.textContent = user.nickname || "ニックネームなし";
    const age = document.createElement("td");
    age.textContent = user.age_group || "年代未設定";
    const gender = document.createElement("td");
    gender.textContent = user.gender || "性別未回答";
    const count = document.createElement("td");
    count.className = "posting-count";
    count.textContent = postingAccountNumberFormat.format(user.postCount);
    row.append(name, age, gender, count);
    fragment.append(row);
  });
  postingAccountElements.list.replaceChildren(fragment);
}

async function loadPostingAccountsPage() {
  try {
    const data = await window.DashboardData.load();
    if (!Array.isArray(data.users) || !Array.isArray(data.drops) || !data.meta?.period) {
      throw new Error("JSONの形式が想定と異なります");
    }
    postingAccountElements.period.textContent = `${postingAccountDateFormat.format(new Date(`${data.meta.period.start}T00:00:00+09:00`))} 〜 ${postingAccountDateFormat.format(new Date(`${data.meta.period.end}T23:59:59+09:00`))}`;
    postingAccountElements.generatedAt.textContent = window.DashboardData.formatTimestamp(data.meta.generated_at);
    window.DashboardData.updateLatestTimestamp(data);
    renderPostingAccounts(data.users, data.drops);
  } catch (error) {
    window.DashboardData.showError();
    postingAccountElements.message.hidden = false;
    postingAccountElements.message.textContent = `投稿アカウントデータを読み込めませんでした。${error.message}`;
    postingAccountElements.userCount.textContent = "0";
    postingAccountElements.postCount.textContent = "0";
    renderPostingAccounts([], []);
  }
}

loadPostingAccountsPage();
