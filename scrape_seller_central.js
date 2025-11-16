/**
 * Amazon Seller Central Inventory Scraper
 *
 * Usage:
 *   1. Log into Amazon Seller Central
 *   2. Navigate to your inventory/manage inventory page
 *   3. Open browser console (F12 or Cmd+Option+I)
 *   4. Paste this entire script and press Enter
 *   5. A CSV file will download automatically
 *
 * Disclaimer: Use responsibly and in accordance with Amazon's Terms of Service.
 */

(async () => {
  const PAGES = 1; // set to 2,3,... if you want it to click "Next" that many times
  const PAGE_DELAY_MS = 1600; // wait between page flips

  function q(sel, root = document) {
    return root.querySelector(sel);
  }
  function qa(sel, root = document) {
    return Array.from(root.querySelectorAll(sel));
  }
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  const table = q('#root [class*="JanusTable-module__table"]');
  if (!table) {
    console.warn("Table not found");
    return;
  }

  const collect = () => {
    // container rows are the divs inside the 2nd child of the table wrapper; each has id == SKU
    const rows = qa(":scope > div:nth-child(2) > div[id]", table);
    const out = [];
    for (const r of rows) {
      const sku = (r.id || "").trim();

      // title: prefer the product link text; fallback to text block line after “Product image”
      const titleEl = r.querySelector(
        'a[href*="/dp/"], a[href*="/gp/product/"]'
      );
      let title = titleEl ? titleEl.innerText.trim() : "";
      if (!title) {
        const block = r.innerText || "";
        const mTitle =
          block
            .split("Product image")[1]
            ?.split("\n")
            .find((s) => s.trim()) || "";
        title = (mTitle || "").trim();
      }

      const img = (r.querySelector("img")?.src || "").trim();
      const blockText = r.innerText || "";

      const asin = (blockText.match(/ASIN\s+([A-Z0-9]{10})/) || [, ""])[1];
      const salesRank = (blockText.match(/Sales rank\s+([\d,]+)/i) || [
        ,
        "",
      ])[1];

      // Featured offer: "$123.45 + $0.00" (sum the two)
      const featuredMatch =
        blockText.match(
          /Featured offer\s+\$([\d.,]+)(?:\s*\+\s*\$([\d.,]+))?/i
        ) || [];
      const featuredPrice = featuredMatch[1]
        ? parseFloat(featuredMatch[1].replace(/,/g, ""))
        : NaN;
      const featuredShip = featuredMatch[2]
        ? parseFloat(featuredMatch[2].replace(/,/g, ""))
        : 0;
      const featuredOffer = isNaN(featuredPrice)
        ? ""
        : (featuredPrice + featuredShip).toFixed(2);

      const totalFeesStr = (blockText.match(/Total fees\s+\$([\d.,]+)/i) || [
        ,
        "",
      ])[1];
      const totalFeesNum = totalFeesStr
        ? parseFloat(totalFeesStr.replace(/,/g, ""))
        : NaN;

      // Targets you can hand to Pearson/Macmillan
      const target50Price = isNaN(featuredPrice)
        ? ""
        : (featuredPrice * 0.5).toFixed(2);
      const netAfterFees =
        !isNaN(featuredPrice) && !isNaN(totalFeesNum)
          ? featuredPrice - totalFeesNum
          : NaN;
      const target50Net = isNaN(netAfterFees)
        ? ""
        : (Math.max(netAfterFees, 0) * 0.5).toFixed(2);

      out.push({
        image: img,
        title,
        ASIN: asin,
        SKU: sku,
        featured_offer: featuredOffer,
        sales_rank: salesRank,
        total_fees: totalFeesStr || "",
        target_50pct_of_price: target50Price,
        target_50pct_of_net_after_fees: target50Net,
      });
    }
    return out;
  };

  let all = [];
  for (let p = 0; p < PAGES; p++) {
    await sleep(600); // let the table stabilize
    all = all.concat(collect());

    // try to click “Next”
    const nextBtn = qa("button, a").find(
      (el) => /next/i.test(el.innerText || "") && !el.disabled
    );
    if (!nextBtn || p === PAGES - 1) break;
    nextBtn.click();
    await sleep(PAGE_DELAY_MS);
  }

  if (!all.length) {
    console.warn("No rows found.");
    return;
  }

  // make CSV and download
  const headers = Object.keys(all[0]);
  const esc = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const csv = [
    headers.join(","),
    ...all.map((o) => headers.map((h) => esc(o[h])).join(",")),
  ].join("\n");

  const blob = new Blob([csv], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "inventory.csv";
  a.click();
  console.log("Rows:", all.length, all);
})();
