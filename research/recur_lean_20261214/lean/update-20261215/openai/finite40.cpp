// Independent, single-threaded enumeration for Sections 2 and 7.
// Build with g++ -O3 -std=c++17 finite40.cpp -o finite40
// Every membership test ends in exact equality. A bit filter can only discard impossible queries.
// All true numbers are below 2^65. Sums and differences fit in 128 unsigned bits.
#include <algorithm>
#include <cstdint>
#include <vector>
#include <numeric>
#include <iostream>
#include <cassert>
using Integer=unsigned __int128;
using Word=uint64_t;
using Values=std::vector<Integer>;
static Integer power(Integer b,int k) {
    Integer v=1;
    for(int i=0;i<k;i++)v*=b;
    return v;
}
static void unique_sort(Values& a) {
    std::sort(a.begin(),a.end());
    a.erase(std::unique(a.begin(),a.end()),a.end());
}
static Values powers(int lo) {
    const Integer bound=Integer(1)<<57;
    Values v;
    v.emplace_back(1);
    for(int k=lo;k<57;k++)for(Integer b=2;;b++) {
        Integer t=power(b,k);
        if(t>=bound)break;
        v.emplace_back(t);
    }
    unique_sort(v);
    return v;
}
// Every k-full number has exactly one expression
// a^k times a product of b_j^(k+j), for 1 <= j < k.
// Each b_j is squarefree and different b_j have no prime in common.
// A prime with exponent v not divisible by k goes in b_(v mod k).
// The remaining exponents are divisible by k. The factor a can contain any prime.
struct Generator {
    int k;
    Integer limit;
    bool odd;
    Values values;
    std::vector<uint8_t> clean;
    Generator(int order,int bits,bool odd_only,unsigned scale) :
        k(order),limit(Integer(1)<<bits),odd(odd_only) {
        size_t m=2;
        while(power(m,k+1)<limit)m*=2;
        clean.assign(m+1,1);
        for(size_t i=2;i*i<=m;++i)
            for(size_t v=i*i;v<=m;v+=i*i)clean[v]=0;
        expand(1,scale,1,false);
        // Include 27 times a 4-full number. When 3 divides that number,
        // the product is itself 4-full and was already generated.
        if(k==4)expand(1,27*scale,1,true);
        auto before=values.size();
        unique_sort(values);
        assert(values.size()==before);
    }
    void expand(int j,Integer pref,Word prior,bool avoid_three) {
        int exponent=(j==k ? k : k+j);
        Integer top=(limit-1)/pref;
        Word step=odd?2:1;
        for(Word b=1;;b+=step) {
            Integer q=power(b,exponent);
            if(q>top)break;
            if(avoid_three&&b%3==0)continue;
            if(j==k)values.emplace_back(pref*q);
            else if(clean[b]&&std::gcd(prior,b)==1)
                expand(j+1,pref*q,prior*b,avoid_three);
        }
    }
};
// A bit table indexed by the lowest 25 bits and a second by a multiplicative mix.
// The final lookup is over sorted integers, including both high and low words.
struct Membership {
    std::vector<Word> low,mixed;
    const Values& actual;
    static Word secondary(Integer n) {
        return ((Word(n)*0xA24BAED4963EE407ULL)^(Word(n>>64)*0x9FB21C651E98DF25ULL))>>36;
    }
    static void set(std::vector<Word>& a,Word x) {
        a[x/64]|=Word(1)<<(x%64);
    }
    static bool test(const std::vector<Word>& a,Word x) {
        return (a[x/64]>>(x%64))&1;
    }
    static constexpr Word mask=(1ULL<<25)-1;
    Membership(const Values& a):low(1<<19),mixed(1<<22),actual(a) {
        for(auto n:a){set(low,Word(n)&mask);set(mixed,secondary(n));}
        for(auto n:a)assert(in(n));
    }
    bool in(Integer n) const {
        return test(low,Word(n)&mask)&&test(mixed,secondary(n))&&
               std::binary_search(actual.begin(),actual.end(),n);
    }
};
static Integer gcd128(Integer a,Integer b) {
    while(b){Integer t=a%b;a=b;b=t;}
    return a;
}
struct Hits {
    Word count=0,primitive=0,xx=0,yy=0;
    void add(Integer x,Integer y) {
        ++count;
        if(gcd128(x,y)==1)++primitive;
        xx+=Word(x);
        yy+=Word(y);
    }
};
static void evaluate(const char* task,const Values& left,const Values& right,const Values& targets,bool diagonal) {
    std::cerr<<task<<" inputs "<<left.size()<<" "<<right.size()<<" "<<targets.size()<<std::endl;
    Membership index(targets);
    Hits plus,minus;
    Word pairs=0;
    assert(!diagonal||left==right);
    for(size_t i=0;i<left.size();i++) {
        auto x=left[i];
        auto begin=diagonal?i:0;
        pairs+=right.size()-begin;
        for(size_t j=begin;j<right.size();j++) {
            auto y=right[j];
            if(index.in(x+y))plus.add(x,y);
            if(index.in(y<x?x-y:y-x))minus.add(x,y);
        }
        if(i%15000==0)std::cerr<<task<<" "<<i<<" "<<pairs<<std::endl;
    }
    std::cout<<task<<","<<left.size()<<","<<right.size()<<","<<targets.size()<<","<<pairs
             <<","<<plus.count<<","<<minus.count<<","<<plus.primitive<<","<<minus.primitive
             <<","<<plus.xx<<","<<plus.yy<<","<<minus.xx<<","<<minus.yy<<std::endl;
}
int main() {
    std::cout<<"search,X,Y,T,pairs,sums,differences,primitive_sums,primitive_differences,sx,sy,dx,dy\n";
    { auto t=powers(3),s=powers(4); evaluate("powers57",s,s,t,true); }
    { Generator x(4,57,false,1),t(3,57,false,1);
      evaluate("full57",x.values,x.values,t.values,true); }
    { Generator x(4,65,true,8),y(4,65,true,1),t(3,65,true,1);
      evaluate("full65",x.values,y.values,t.values,false); }
}
