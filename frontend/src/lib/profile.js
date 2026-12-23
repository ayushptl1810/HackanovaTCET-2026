// Choices shared by the eligibility questionnaire and the family check.
export const STATES = [
  "Andaman And Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar",
  "Chandigarh", "Chhattisgarh", "Dadra And Nagar Haveli And Daman And Diu", "Delhi", "Goa",
  "Gujarat", "Haryana", "Himachal Pradesh", "Jammu And Kashmir", "Jharkhand", "Karnataka",
  "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
  "Mizoram", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
  "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
];

// ids must match GROUPS in backend/services/criteria.py
export const GROUPS = [
  { id: "people with disabilities", en: "Person with a disability", hi: "दिव्यांग" },
  { id: "scheduled castes", en: "Scheduled Caste (SC)", hi: "अनुसूचित जाति" },
  { id: "scheduled tribes", en: "Scheduled Tribe (ST)", hi: "अनुसूचित जनजाति" },
  { id: "backward classes", en: "Other Backward Class (OBC)", hi: "अन्य पिछड़ा वर्ग" },
  { id: "minority communities", en: "Minority community", hi: "अल्पसंख्यक" },
  { id: "below poverty line households", en: "Below poverty line (BPL card)", hi: "बीपीएल कार्ड" },
  { id: "ex-servicemen families", en: "Ex-serviceman or family", hi: "भूतपूर्व सैनिक परिवार" },
  { id: "registered workers", en: "Registered construction / beedi / mine worker", hi: "पंजीकृत श्रमिक" },
  { id: "safai karamcharis", en: "Safai karamchari or family", hi: "सफाई कर्मचारी" },
  { id: "fishermen", en: "Fisherman", hi: "मछुआरा" },
  { id: "weavers and artisans", en: "Weaver or artisan", hi: "बुनकर या कारीगर" },
  { id: "faculty members and institutions", en: "College faculty / researcher", hi: "संकाय / शोधकर्ता" },
];

export const incomeSlab = (rupees) => (rupees <= 200000 ? "1" : rupees <= 500000 ? "2" : "3");
export const ageSlab = (age) => (age < 18 ? "1" : age <= 35 ? "2" : age <= 59 ? "3" : "4");
