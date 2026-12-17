# Start a project

The usual path is the `request:repository` form of [iac](https://github.com/GregoireF/iac): its answers
create the repository, then the template renders it. To render one by hand:

1. Install Copier: `pipx install copier`.
2. Render the template and answer the questions:

   ```sh
   copier copy --trust gh:GregoireF/templates my-project
   ```

   A wrong combination is refused with its reason, for example `A action takes one of these stacks:
   typescript, go, python, docs.`
3. Write the files of the norms and create the labels and issues:

   ```sh
   cd my-project
   actionshelf sync
   ship sync
   ship roadmap sync
   ```

4. Fill in the parts of `README.md` left as comments (Why, Quick start), then deliver the first pull
   request with `ship`.