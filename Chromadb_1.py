import chromadb
# for importing the lib
chroma_client=chromadb.Client()
# make the db client 

collection=chroma_client.create_collection(name="my_collection")
# makes the collectin where we will store our embeddings , documentaion and any metadatas

collection.add(ids=["id1","id2"],documents=["This is first documents", "This is the second documents"])

# now we have added this new docuemtns with ids

answer=collection.query( query_texts=["This is a query document about hawaii"], # Chroma will embed this for you
    n_results=2 # how many results to return
)
print(answer)
