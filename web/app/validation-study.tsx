"use client";
import { useEffect } from "react";
export function ValidationStudy() {
  useEffect(() => {
    if (document.getElementById("validation-module")) return;
    const script = document.createElement("script");
    script.id = "validation-module";
    script.type = "module";
    script.src = "/study.js";
    document.head.appendChild(script);
  }, []);
  return (
    <>
      {" "}
      <link rel="stylesheet" href="/study.css" />{" "}
      <div id="study-pending" popover="auto">
        <span role="status">Opening study…</span>
        <a href="?study=rounding">Reload study</a>
      </div>
      <section className="study-shelf" aria-labelledby="study-entry">
        <img
          loading="lazy"
          width="1200"
          height="630"
          src="/og.png"
          alt="Current pace versus holding the balance. At the third quarter, projecting the current pace beats holding the balance in all five Apple years. For Microsoft in the same fiscal years, only two wins survive uncertainty from rounded disclosures."
        />
        <div>
          <span className="study-kicker">Apple and Microsoft · Archived quarterly releases</span>
          <h2 id="study-entry">Would the same rule work for Microsoft?</h2>
          <p>
            At the third quarter, projecting the current pace beats holding the balance in all five
            Apple years. For Microsoft in the same fiscal years, only two wins survive uncertainty
            from rounded disclosures.
          </p>
          <button
            type="button"
            data-study-open="entry"
            popoverTarget="study-pending"
            popoverTargetAction="show"
            aria-haspopup="dialog"
          >
            Explore the evidence
          </button>
        </div>
      </section>{" "}
    </>
  );
}
