# Contributing to Smart AI Memory System

First off, thank you for considering contributing to the Smart AI Memory System! It's people like you that make this open-source tool robust and scalable.

## Where do I go from here?

If you've noticed a bug or have a feature request, make one! It's generally best if you get confirmation of your bug or approval for your feature request before starting to code.

## Fork & create a branch

If this is something you think you can fix, then fork this repository and create a branch with a descriptive name.

## Get the test suite running

Make sure your Docker environment is running locally:
```bash
cd smart_memory_core
docker compose up -d --build
```
Then run the python tests:
```bash
python3 test_api.py
```

## Implement your fix or feature

At this point, you're ready to make your changes! Feel free to ask for help; everyone is a beginner at first 😸

## Make a Pull Request

At this point, you should switch back to your master branch and make sure it's up to date with this repository's master branch. Once your commit history is clean, create a Pull Request!
