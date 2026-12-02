1
# Referral offer data tool

This tool helps you enter casino referral offers after you sign up and obtain your personal referral link. It does not create accounts or scrape private pages.

From the repository root, run:

```powershell
python .\data-tools\collect_referral_offers.py
```

The script asks for each offer and appends it to `app/src/main/assets/referral_links.csv`, which the app loads. The default region is Pakistan. Enter an official public page in `SourceURL` so you can verify the offer terms; your personal referral link is stored in `ReferralLink`. Leave the operator name blank to finish.

To write to a different CSV or change the default market:

```powershell
python .\data-tools\collect_referral_offers.py --output .\data-tools\referral_links.csv --region Pakistan
```

After adding offers, rebuild/reinstall the Android app to include the updated asset. Confirm that each operator and offer is legal and available in your market, and verify eligibility and terms on the operator's official site.
