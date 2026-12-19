# Profile README Builder

Create your own beautiful GitHub profile README without writing Markdown manually.

**Profile README Builder** is a free, open-source tool that helps you create a personalized GitHub profile page. Add your details, choose a design, preview it, and generate your README.

## ✨ What can you do?

- Choose from multiple README designs.
- Add your bio, skills, projects, and experience.
- Preview your profile before generating it.
- Generate a GitHub-ready `README.md`.
- Export your README and assets.

## 🚀 Getting Started

Follow these simple steps to create your own GitHub profile README.

### Step 1: Get the project

Choose either of the following methods.

**Option 1: Fork the repository (Recommended)**

Forking creates your own copy of this project on GitHub. You can customize it and keep it in your account.

1. Open the [Profile README Builder repository](https://github.com/Omkar-git-hub/profile-readme-builder).
2. Click the **Fork** button.
3. Select your GitHub account.
4. Click **Create fork**.

Now you have your own copy of the project!

Clone your fork:

```bash
git clone https://github.com/YOUR-USERNAME/profile-readme-builder.git
```

Replace `YOUR-USERNAME` with your GitHub username.

**Option 2: Clone directly**

Want to try the project without forking? Clone the original repository directly.

```bash
git clone https://github.com/Omkar-git-hub/profile-readme-builder.git
```

### Step 2: Open the project folder

Move into the downloaded project directory.

```bash
cd profile-readme-builder
```

### Step 3: Create a virtual environment

Create an isolated Python environment for the project.

```bash
python -m venv .venv
```

Activate it:

**Windows (PowerShell)**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### Step 4: Install dependencies

Install the project and its required packages.

```bash
pip install -e ".[dev]"
```

### Step 5: Create your profile configuration

Generate your personal configuration file.

```bash
profileforge init
```

This creates `profile.yml`, where you can add your information.

### Step 6: Add your details

Open `profile.yml` in VS Code and update it with your information.

Add details such as:

- Name and short introduction
- Skills and technologies
- Projects
- Work experience
- Education
- GitHub and social links

Save the file after editing.

### Step 7: Choose your design

Start the local Preview Studio.

```bash
profileforge studio
```

Open this address in your browser:

[**http://127.0.0.1:8000**](http://127.0.0.1:8000)

Select your preferred template from the design dropdown and preview your profile.

### Step 8: Generate your README

Once you are happy with the design, generate your profile README.

```bash
profileforge generate
```

Your generated files will be available in the `output/` folder.

### Step 9: Upload to GitHub

1. Open GitHub and create a **public repository**.
2. Name the repository exactly the same as your GitHub username.
3. Upload `README.md` and the generated assets from the `output/` folder.
4. Save your changes.

Your GitHub profile README is ready!

## 📁 Project Information

| Detail | Information |
|---|---|
| Project | Profile README Builder |
| Type | Open-source Python tool |
| Configuration | YAML |
| Output | GitHub README and SVG assets |
| Platform | Windows, Linux and macOS |
| License | MIT |

## 📚 Documentation

For advanced configuration and development details, check the [Documentation](docs/).

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome!

If you like this project, consider giving it a ⭐ on GitHub.

## 📄 License

This project is licensed under the MIT License.
