#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){int n=atoi(v[1]);char*s=calloc(n+1,1);int k=0;for(long i=2;i<=n;i++){if(!s[i]){k++;for(long j=i*i;j<=n;j+=i)s[j]=1;}}printf("%d\n",k);return 0;}
