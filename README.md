# QR Message

Type a message, add photos, click **Generate QR**. Whoever scans the code sees
the message and photos on this website.

A QR code can hold only about 3 KB, so it stores a link to the message, not the
photos themselves. Anyone who has the QR code or link can open the message.

## Run on your computer

```
pip install -r requirements.txt
python -m streamlit run app.py
```

Codes made on `localhost` open only on that computer. Deploy the app to share them.

## Deploy for free

### 1. Create storage (Supabase)

Streamlit's free hosting erases saved files when the app restarts, which would
break old QR codes. Supabase keeps them.

1. Create a project at https://supabase.com.
2. Under **Storage**, create a bucket named `messages`. Keep it **private**.
3. In the project's settings, copy the project URL and a **secret** API key
   (called `service_role` in older projects).

### 2. Put the code on GitHub

Create a repository and upload `app.py`, `storage.py`, `requirements.txt`,
`.gitignore` and the `.streamlit` folder (it holds only `config.toml`, which
limits photo size). Never upload your Supabase key.

### 3. Deploy on Streamlit

1. Go to https://share.streamlit.io, sign in with GitHub and create an app from
   the repository, with `app.py` as the main file.
2. In the app's **Settings > Secrets**, paste this with your own values:

   ```toml
   SUPABASE_URL = "https://your-project.supabase.co"
   SUPABASE_KEY = "your-secret-key"
   PUBLIC_URL = "https://your-app.streamlit.app"
   ```

3. In the app's sharing settings, make the app public, so people who scan a
   code are not asked to sign in.

After a period with no visitors, free Streamlit apps go to sleep. The first
person to scan a code then may need to tap a button to wake the app.
